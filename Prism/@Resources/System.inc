; Shared system measures (numbers only, safe in formulas). Cheap: 1-30 s updates.
[MCPU]
Measure=CPU
AverageSize=3

[MGPURaw]
Measure=Plugin
Plugin=UsageMonitor
Alias=GPU
Index=0
MinValue=0
MaxValue=100
AverageSize=3

[MGPU]
Measure=Calc
Formula=Clamp(MGPURaw, 0, 100)
MinValue=0
MaxValue=100

[MRAMUsed]
Measure=PhysicalMemory
UpdateDivider=2

[MRAMTot]
Measure=PhysicalMemory
Total=1
UpdateDivider=-1

[MRAM]
Measure=Calc
Formula=MRAMTot > 0 ? MRAMUsed / MRAMTot * 100 : 0
MinValue=0
MaxValue=100
UpdateDivider=2

[MDiskUsed]
Measure=FreeDiskSpace
Drive=F:
InvertMeasure=1
UpdateDivider=30

[MDiskFree]
Measure=FreeDiskSpace
Drive=F:
UpdateDivider=30

[MDiskTot]
Measure=FreeDiskSpace
Drive=F:
Total=1
UpdateDivider=-1

[MDISK]
Measure=Calc
Formula=MDiskTot > 0 ? MDiskUsed / MDiskTot * 100 : 0
MinValue=0
MaxValue=100
UpdateDivider=30
