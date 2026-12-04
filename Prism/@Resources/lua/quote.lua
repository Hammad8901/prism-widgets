-- Prism quote of the day: one quote per day, picked by day of year.
local Q = {
  {'The impediment to action advances action. What stands in the way becomes the way.', 'Marcus Aurelius'},
  {'We suffer more often in imagination than in reality.', 'Seneca'},
  {'A journey of a thousand miles begins with a single step.', 'Lao Tzu'},
  {'It does not matter how slowly you go as long as you do not stop.', 'Confucius'},
  {'Simplicity is the ultimate sophistication.', 'Leonardo da Vinci'},
  {'Well done is better than well said.', 'Benjamin Franklin'},
  {'You have power over your mind, not outside events. Realize this, and you will find strength.', 'Marcus Aurelius'},
  {'Nature does not hurry, yet everything is accomplished.', 'Lao Tzu'},
  {'What you do today can improve all your tomorrows.', 'Ralph Marston'},
  {'The secret of getting ahead is getting started.', 'Mark Twain'},
  {'Waste no more time arguing what a good man should be. Be one.', 'Marcus Aurelius'},
  {'He who has a why to live can bear almost any how.', 'Friedrich Nietzsche'},
  {'Knowing is not enough; we must apply.', 'Johann Wolfgang von Goethe'},
  {'Make it work, make it right, make it fast.', 'Kent Beck'},
  {'Simple things should be simple, complex things should be possible.', 'Alan Kay'},
  {'The best way to predict the future is to invent it.', 'Alan Kay'},
  {'Quality is not an act, it is a habit.', 'Will Durant'},
  {'Begin at once to live, and count each separate day as a separate life.', 'Seneca'},
  {'Very little is needed to make a happy life.', 'Marcus Aurelius'},
  {'The man who moves a mountain begins by carrying away small stones.', 'Confucius'},
  {'An unexamined life is not worth living.', 'Socrates'},
  {'Discipline equals freedom.', 'Jocko Willink'},
  {'The obstacle is the way.', 'Ryan Holiday'},
  {'Stay hungry, stay foolish.', 'Stewart Brand'},
  {'Done is better than perfect.', 'Sheryl Sandberg'},
  {'Focus on being productive instead of busy.', 'Tim Ferriss'},
  {'Small deeds done are better than great deeds planned.', 'Peter Marshall'},
}

local lastDay = -1
function Update()
  local yday = tonumber(os.date('%j'))
  if yday ~= lastDay then
    local q = Q[(yday % #Q) + 1]
    SKIN:Bang('!SetOption', 'MeterQuote', 'Text', q[1])
    SKIN:Bang('!SetOption', 'MeterAuthor', 'Text', q[2])
    SKIN:Bang('!UpdateMeter', '*')
    SKIN:Bang('!Redraw')
    lastDay = yday
  end
  return 0
end
