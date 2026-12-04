-- Prism note: shows note.txt (double-click the widget to edit it in Notepad).
local last = nil

function Update()
  local path = SKIN:GetVariable('@') .. 'note.txt'
  local f = io.open(path, 'r')
  local text = 'Double-click to write a note.'
  if f then
    local s = f:read('*a') or ''
    f:close()
    s = s:gsub('^%s+', ''):gsub('%s+$', '')
    if s ~= '' then text = s end
  end
  if text ~= last then
    SKIN:Bang('!SetOption', 'MeterNote', 'Text', text)
    SKIN:Bang('!UpdateMeter', '*')
    SKIN:Bang('!Redraw')
    last = text
  end
  return 0
end
