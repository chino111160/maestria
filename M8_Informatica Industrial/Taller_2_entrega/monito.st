PROGRAM p1
VAR
pulsador AT %IX100.0 : BOOL; led AT %QX100.0 : BOOL;
ventilador AT %QX100.1 : BOOL; temp AT %IW100 : INT;
co2 AT %IW101 : INT; consigna AT %IW102 : INT;
umbral AT %IW103 : INT;
END_VAR

led := pulsador; ventilador := co2 > umbral;

END_PROGRAM

CONFIGURATION Config0

RESOURCE Res0 ON PLC

TASK task0(INTERVAL := T#100ms, PRIORITY := 0);

PROGRAM instance0 WITH task0 : p1;

END_RESOURCE

END_CONFIGURATION
