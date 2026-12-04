-- Prism binary clock (BCD): columns H H M M S S, rows = bit 8 4 2 1.
local BITS = {2, 4, 3, 4, 3, 4}
local state = {}

function Update()
  local t = os.date('*t')
  local digits = {
    math.floor(t.hour / 10), t.hour % 10,
    math.floor(t.min / 10), t.min % 10,
    math.floor(t.sec / 10), t.sec % 10,
  }
  local changed = false
  for c = 1, 6 do
    for b = 0, BITS[c] - 1 do
      local on = math.floor(digits[c] / (2 ^ b)) % 2 == 1
      local name = 'Bit' .. c .. '_' .. b
      if state[name] ~= on then
        SKIN:Bang(on and '!ShowMeter' or '!HideMeter', name)
        state[name] = on
        changed = true
      end
    end
  end
  if changed then SKIN:Bang('!Redraw') end
  return 0
end
