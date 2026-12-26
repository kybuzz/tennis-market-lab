"""The scorer.  Agents can ask for these tests, but they cannot change them or see the held-out seasons."""
from dataclasses import replace

import numpy as np

from analysis import FIRST_BLEND, MAX_GAP, START, TUNE_FROM, add_forecasts, long_form
from tennis_lab.data import load_matches
from tennis_lab.elo import EloSettings, forecast, rating_gaps, tune
from tennis_lab.odds import devig
from tennis_lab.stats import cluster_ci, logit, walk_forward

DISCOVERY = (START, 2018)   # agents see results from these seasons
HOLDOUT = (2019, 2100)      # scored once per idea, after the agents have stopped proposing
MIN_N = 300                 # fewer matches or bets than this cannot pass

ELO = {"k": (20, 500, 250.0), "offset": (1, 20, 5.0), "decay": (0, 0.6, 0.4),
       "surface_weight": (0, 1, 0.5), "shrink": (0.5, 1.2, 1.0)}
# A number field is (lowest, highest, default).  A choice field lists its options, default first.
FIELDS = {
    "forecast": ELO,
    "blend": ELO,
    "bet": {"price": ("pinnacle", "bet365", "best", "average"),
            "side": ("any", "favourite", "underdog"),
            "min_odds": (1, 100, 1.0), "max_odds": (1, 1000, 1000.0),
            "value": ("none", "elo", "pinnacle_fair"), "min_value": (-0.5, 1, 0.0),
            "max_over_pinnacle": (1, MAX_GAP, MAX_GAP),
            "tour": ("any", "ATP", "WTA"), "surface": ("any", "Hard", "Clay", "Grass")},
}
ATTACKS = {
    "margin_method": {"method": ("shin", "proportional")},
    "price": {"price": ("bet365", "pinnacle", "average")},
    "cap": {"max_over_pinnacle": (1, MAX_GAP, 1.1)},
    "haircut": {"percent": (0.1, 10, 1.0)},
    "completed_only": {},
    "halves": {},
}
MEASURES = {"forecast": "log loss better than Pinnacle's closing odds (positive beats the market)",
            "blend": "log loss gained by adding this Elo to Pinnacle's odds, each season fitted on earlier ones",
            "bet": "return per unit staked, flat stakes"}


def fill(values, fields):
    """Validate against `fields` and fill in defaults.  Raises ValueError on anything unexpected."""
    if not isinstance(values, dict):
        raise ValueError("expected an object")
    unknown = set(values) - set(fields)
    if unknown:
        raise ValueError(f"unknown fields: {sorted(unknown)}")
    out = {}
    for name, rule in fields.items():
        value = values.get(name, rule[-1] if isinstance(rule[0], (int, float)) else rule[0])
        if isinstance(rule[0], str):
            if value not in rule:
                raise ValueError(f"{name} must be one of {list(rule)}")
        else:
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not rule[0] <= value <= rule[1]:
                raise ValueError(f"{name} must be a number from {rule[0]} to {rule[1]}")
            value = float(value)
        out[name] = value
    return out


def check_spec(spec):
    """A complete, valid copy of a test request such as {"kind": "bet", "price": "best"}."""
    spec = dict(spec) if isinstance(spec, dict) else {}
    kind = spec.pop("kind", None)
    if kind not in FIELDS:
        raise ValueError(f"kind must be one of {list(FIELDS)}")
    return {"kind": kind, **fill(spec, FIELDS[kind])}


def check_attack(attack):
    attack = dict(attack) if isinstance(attack, dict) else {}
    name = attack.pop("attack", None)
    if name not in ATTACKS:
        raise ValueError(f"attack must be one of {list(ATTACKS)}")
    return {"attack": name, **fill(attack, ATTACKS[name])}


class Lab:
    def __init__(self, df):
        self.df = df
        tune_on = df.year.between(TUNE_FROM, START - 1) & (df.status == "completed")
        self.tuned = tune(df, tune_on.to_numpy())
        self.d = add_forecasts(df, self.tuned)
        self._gaps, self._sides = {}, {}

    @classmethod
    def load(cls, root):
        return cls(load_matches(root))

    def run(self, spec, period, attack=None):
        """Score one idea on the seasons in `period`.  The idea passes if the whole 95% interval is above zero."""
        spec = check_spec(spec)
        attack = check_attack(attack) if attack else {"attack": None}
        if attack["attack"] == "halves":
            first, last = period[0], min(period[1], int(self.d.year.max()))
            middle = (first + last) // 2
            parts = [self.run(spec, part) for part in ((first, middle), (middle + 1, last))]
            return {"parts": parts, "passes": all(part["n"] > 0 and part["value"] > 0 for part in parts)}
        if spec["kind"] == "bet":
            x, groups = self._bet(spec, period, attack)
        elif attack["attack"] in (None, "margin_method"):
            x, groups = self._forecast(spec, period, attack.get("method", "power"))
        else:
            raise ValueError(f"{attack['attack']} only applies to bets")
        if len(x) == 0:
            return {"n": 0, "value": None, "low": None, "high": None, "passes": False}
        low, high = cluster_ci(x, groups)
        return {"n": len(x), "value": float(np.mean(x)), "low": float(low), "high": float(high),
                "passes": bool(len(x) >= MIN_N and low > 0)}

    def _forecast(self, spec, period, method):
        d = self.d
        settings = EloSettings(**{name: spec[name] for name in ELO})
        key = (settings.k, settings.offset, settings.decay)
        if key not in self._gaps:
            self._gaps[key] = rating_gaps(self.df, replace(settings, surface_weight=0.5, shrink=1.0))[0]
        p_elo = forecast(self._gaps[key][d.index], settings)
        p_pin = devig(d.PSW, d.PSL, method)
        inside = d.year.between(*period).to_numpy()
        if spec["kind"] == "forecast":
            better = np.log(p_elo) - np.log(p_pin)
        else:
            market = logit(p_pin)[:, None]
            both = np.column_stack([market, logit(p_elo)])
            inside = inside & (d.year >= FIRST_BLEND).to_numpy()
            better = np.log(walk_forward(both, d.year, FIRST_BLEND)) - np.log(walk_forward(market, d.year, FIRST_BLEND))
        return better[inside], d.event[inside]

    def _bet(self, spec, period, attack):
        method = attack.get("method", "power")
        if method not in self._sides:
            self._sides[method] = long_form(self.d.assign(p_pin=devig(self.d.PSW, self.d.PSL, method)))
        s = self._sides[method]
        price = s[attack.get("price", spec["price"])]
        cap = min(spec["max_over_pinnacle"], attack.get("max_over_pinnacle", MAX_GAP))
        take = (s.year.between(*period) & price.notna() & (price <= cap * s.pinnacle)
                & s.pinnacle.between(spec["min_odds"], spec["max_odds"]))
        if spec["side"] != "any":
            take &= (s.pinnacle < s.opponent) if spec["side"] == "favourite" else (s.pinnacle > s.opponent)
        if spec["value"] != "none":
            p = s.p_elo if spec["value"] == "elo" else s.p_pin
            take &= p * price - 1 > spec["min_value"]
        for column in ("tour", "surface"):
            if spec[column] != "any":
                take &= s[column] == spec[column]
        if attack["attack"] == "completed_only":
            take &= s.status == "completed"
        paid = price[take] * (1 - attack.get("percent", 0) / 100)
        return (s.won[take] * paid - 1).to_numpy(), s.event[take]
