"""OPC UA channels exposed by the laboratory MultiTanque."""

MULTITANK_NODE_IDS = {
    "CtrlBValve": "ns=3;i=1014",
    "CtrlBomba": "ns=3;i=1011",
    "CtrlPValve": "ns=3;i=1012",
    "CtrlSValve": "ns=3;i=1013",
    "NivelTanque1": "ns=3;i=1015",
    "NivelTanque2": "ns=3;i=1016",
    "Remote": "ns=3;i=1010",
    "State": "ns=3;i=1017",
}

ACTUATORS = ("CtrlBomba", "CtrlBValve", "CtrlPValve", "CtrlSValve")
LEVELS = ("NivelTanque1", "NivelTanque2")

