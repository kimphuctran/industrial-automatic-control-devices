FUNCTION_BLOCK FB_Inspect
VAR_INPUT
    Run : BOOL;
    Present : BOOL;
    QualityOK : BOOL;
    MassG : DINT;
END_VAR
VAR_OUTPUT
    StateCode : USINT := 0;
    EventCode : USINT := 0;
END_VAR

EventCode := 0;
IF NOT Run THEN
    StateCode := 0;
ELSIF StateCode = 0 THEN
    StateCode := 1;
ELSIF NOT Present THEN
    StateCode := 2;
ELSIF StateCode = 2 THEN
    StateCode := 1;
    IF QualityOK AND (MassG >= 990) AND (MassG <= 1010) THEN
        EventCode := 1;
    ELSE
        EventCode := 2;
    END_IF;
END_IF;
END_FUNCTION_BLOCK
