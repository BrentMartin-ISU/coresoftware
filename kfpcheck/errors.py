"""The one error a stage raises to end the check: printed as "FAIL <stage>: <reason>", exit 1."""


class Fail(Exception):
    def __init__(self, stage: str, reason: str):
        super().__init__(f"FAIL {stage}: {reason}")
