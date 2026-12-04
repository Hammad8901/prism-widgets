-- Prism word clock: "IT'S / QUARTER PAST / FIVE"
local HOURS = {'TWELVE','ONE','TWO','THREE','FOUR','FIVE','SIX','SEVEN','EIGHT','NINE','TEN','ELEVEN'}
local MINS = {
  [0] = "O'CLOCK", [5] = 'FIVE PAST', [10] = 'TEN PAST', [15] = 'QUARTER PAST',
  [20] = 'TWENTY PAST', [25] = 'TWENTY-FIVE PAST', [30] = 'HALF PAST',
  [35] = 'TWENTY-FIVE TO', [40] = 'TWENTY TO', [45] = 'QUARTER TO',
  [50] = 'TEN TO', [55] = 'FIVE TO',
}
local last = ''

function Update()
  local t = os.date('*t')
  local m5 = math.floor((t.min + 2.5) / 5) * 5
  local h = t.hour
  if m5 == 60 then m5 = 0; h = h + 1 end
  if m5 >= 35 then h = h + 1 end
  local hourWord = HOURS[(h % 12) + 1]
  local lead, mid
  if m5 == 0 then
    lead, mid = "IT'S EXACTLY", nil
  else
    lead, mid = "IT'S", MINS[m5]
  end
  local exact = (t.min % 5 == 0) and '' or ((t.min % 5 < 3) and 'JUST AFTER' or 'ALMOST')
  if m5 == 0 then mid = hourWord; hourWord = "O'CLOCK" end
  local part = (t.hour < 5 and 'at night') or (t.hour < 12 and 'in the morning') or (t.hour < 17 and 'in the afternoon') or (t.hour < 21 and 'in the evening') or 'at night'
  local key = lead .. mid .. hourWord .. exact .. part
  if key ~= last then
    SKIN:Bang('!SetOption', 'MeterLead', 'Text', (exact ~= '' and ("IT'S " .. exact) or lead))
    SKIN:Bang('!SetOption', 'MeterMid', 'Text', mid)
    SKIN:Bang('!SetOption', 'MeterHour', 'Text', hourWord)
    SKIN:Bang('!SetOption', 'MeterPart', 'Text', part)
    SKIN:Bang('!UpdateMeterGroup', 'Words')
    SKIN:Bang('!Redraw')
    last = key
  end
  return 0
end
