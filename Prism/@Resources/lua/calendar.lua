-- Prism calendar: fills 42 day cells (Monday first) and moves the "today" marker.
local lastKey = ''

local function daysIn(y, m)
  return os.date('*t', os.time{year = y, month = m + 1, day = 0}).day
end

function Update()
  local t = os.date('*t')
  local key = t.year .. '-' .. t.month .. '-' .. t.day
  if key == lastKey then return 0 end
  lastKey = key

  local first = os.date('*t', os.time{year = t.year, month = t.month, day = 1})
  local lead = (first.wday + 5) % 7            -- Monday = 0
  local n = daysIn(t.year, t.month)
  local prevN = daysIn(t.year, t.month - 1)
  local dim = SKIN:GetVariable('TextFaint2')
  local txt = SKIN:GetVariable('Text')
  local todayCell = 0

  for i = 1, 42 do
    local d, colour
    local k = i - lead
    if k < 1 then d = prevN + k; colour = dim
    elseif k > n then d = k - n; colour = dim
    else d = k; colour = txt; if k == t.day then todayCell = i end end
    SKIN:Bang('!SetOption', 'C' .. i, 'Text', tostring(d))
    SKIN:Bang('!SetOption', 'C' .. i, 'FontColor', colour)
  end
  if todayCell > 0 then
    local col = (todayCell - 1) % 7
    local row = math.floor((todayCell - 1) / 7)
    SKIN:Bang('!SetVariable', 'TodayCol', col)
    SKIN:Bang('!SetVariable', 'TodayRow', row)
    SKIN:Bang('!SetOption', 'C' .. todayCell, 'FontColor', SKIN:GetVariable('OnAccent'))
  end
  SKIN:Bang('!SetOption', 'MeterMonth', 'Text', os.date('%B'):upper())
  SKIN:Bang('!SetOption', 'MeterYear', 'Text', os.date('%Y'))
  SKIN:Bang('!UpdateMeter', '*')
  SKIN:Bang('!Redraw')
  return 0
end
