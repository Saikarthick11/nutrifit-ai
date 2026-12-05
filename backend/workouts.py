"""Activity matching and grounded summaries of confirmed workout records."""
import re
from collections import defaultdict
from datetime import date, timedelta

ALIASES={
    'run':'running','ran':'running','running':'running',
    'walk':'walking','walked':'walking','walking':'walking',
    'weight training':'weight training','weight lifting':'weight training','weightlifting':'weight training',
    'lift weights':'weight training','lifted weights':'weight training','weights':'weight training',
    'strength training':'weight training','resistance training':'weight training',
    'cycle':'cycling','cycled':'cycling','cycling':'cycling',
    'swim':'swimming','swam':'swimming','swimming':'swimming',
    'jog':'jogging','jogged':'jogging','jogging':'jogging',
    'hike':'hiking','hiked':'hiking','hiking':'hiking',
    'row':'rowing','rowed':'rowing','rowing':'rowing',
    'dance':'dancing','danced':'dancing','dancing':'dancing','yoga':'yoga',
}

def activity_name(value):
    name=' '.join(re.sub(r'[^\w ]',' ',value.casefold()).split()).removesuffix(' session').removesuffix(' sessions')
    return ALIASES.get(name,name)


def quick_workout_query(text,today,scope,previous=None):
    """Narrow starter/follow-up grammar; other phrasing uses the structured planner."""
    text=' '.join(text.lower().split()).rstrip('?.!')
    explicit=None
    patterns=[
        (r' (?:in |during )?this week$',lambda m:(today-timedelta(days=today.weekday()),today)),
        (r' (?:in |during )?last week$',lambda m:(today-timedelta(days=today.weekday()+7),today-timedelta(days=today.weekday()+1))),
        (r' (?:in |during |over )?(?:the )?last (\d{1,3}) days$',lambda m:(today-timedelta(days=int(m[1])-1),today) if 1<=int(m[1])<=366 else None),
        (r' (today|yesterday)$',lambda m:((today if m[1]=='today' else today-timedelta(days=1)),)*2),
        (r' from (\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})$',lambda m:(date.fromisoformat(m[1]),date.fromisoformat(m[2]))),
    ]
    # Allow date-only follow-ups to a workout answer.
    if previous and previous.topic=='workouts' and text in ('this week','last week','today','yesterday'):
        text='show my workouts '+text
        inherited=True
    else: inherited=False
    for pattern,resolve in patterns:
        m=re.search(pattern,text)
        if m:
            try: explicit=resolve(m)
            except ValueError:return None
            if explicit is None:return None
            text=text[:m.start()];break
    match=re.fullmatch(r'(?:(?:which|what) (?:days|dates) did i (?:do |go |have |perform |practice )?|(?:show|list|summarize) (?:my )?|how (?:long|many minutes) did i (?:spend )?(?:do |go |have |perform )?|(?:and |what about ))(.+)',text)
    if not match:return None
    raw=match[1].strip()
    if raw not in ('all workouts','workouts'):raw=re.sub(r' (?:workouts|sessions)$','',raw)
    if raw in ('workouts','exercise','exercised','work out','all workouts','all activities'):
        types=list(previous.workout_types) if inherited else []
    else:
        names=re.split(r' (?:or|and) ',raw)
        if any(n not in ALIASES for n in names):return None
        types=list(dict.fromkeys(activity_name(n) for n in names))
    if previous and previous.topic=='workouts':
        start,end=previous.start,previous.end
        compare=previous.compare
    else:
        start=today-timedelta(days=6) if scope=='weekly' else today;end=today;compare=False
    if explicit:start,end=explicit
    return dict(start=start,end=end,topic='workouts',workout_types=types,compare=compare)


def workout_reply(records,start,end,requested):
    filters={activity_name(x) for x in requested}
    rows=[]
    for r in records:
        if r['extraction']['intent'] not in ('workout_log','mixed_log'):continue
        for w in r['extraction'].get('workouts',[]):
            name=activity_name(w['name'])
            if not filters or name in filters:rows.append((r['date'],name,w.get('duration_minutes')))
    lines=[f'{start.isoformat()} to {end.isoformat()}']
    if filters:lines.append('Activities: '+', '.join(sorted(filters))+'.')
    if not rows:
        lines.append('No matching workouts logged in this date range.' if filters else 'No workouts logged in this date range.')
    else:
        known=[v for _,_,v in rows if isinstance(v,(int,float)) and not isinstance(v,bool) and v>0]
        missing=len(rows)-len(known)
        total=f'{sum(known):g} '+('known minutes total' if missing else 'minutes total') if known else 'duration unavailable'
        lines.append(f'{len(rows)} recorded workout(s), {total}.')
        lines.append(f'Logged on {len({day for day,_,_ in rows})} day(s).')
        grouped=defaultdict(list)
        for day,name,minutes in rows:grouped[(day,name)].append(minutes)
        for (day,name),values in sorted(grouped.items()):
            known_values=[v for v in values if isinstance(v,(int,float)) and not isinstance(v,bool) and v>0]
            duration=f'{sum(known_values):g} minutes' if known_values else 'duration unavailable'
            if len(known_values)<len(values) and known_values:duration+=' (partial)'
            lines.append(f'{date.fromisoformat(day):%A}, {day}: {name}, {duration}.')
        if missing:lines.append(f'Duration missing for {missing} logged workout(s); totals are incomplete.')
    lines.append('Based on confirmed entries. Days without logs do not establish rest days.')
    return '\n'.join(lines)
