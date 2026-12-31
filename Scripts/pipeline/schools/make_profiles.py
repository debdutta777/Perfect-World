# One-time authoring helper: writes the twelve school_profile records, ten institution records and the stratum budgets.
import json, os
C = 'D:/PWWork/worktrees/w-school/Data/Content/'

def r(id, name, rupees, award=False, limit=None, places='', **bars):
    out = {'id': id, 'name': name, 'award': award, 'monthlyRupees': rupees}
    if limit is not None: out['maxHouseholdRank'] = limit
    for k in ('minMarks', 'minPhysical', 'minTechnical', 'minCreative'):
        if k in bars: out[k] = bars[k]
    out['places'] = places
    return out

OPEN = 'Every student who applies.'
FREE = 'Every student who applies from a household with little money or from a children\'s home.'
FEW = 'Very few each year.'

S = [
 dict(key='nabapara_vidyalaya', name='Nabapara Vidyalaya', type='government_aided', district='nabapara', area='Nabapara, in the north of the city', new=False,
  character="The neighbourhood's own school. The teachers know every lane and most of the families.",
  strengths=['Close to home', 'Patient teachers', 'Drama and football'],
  drawbacks=['Big classes', 'One set of laboratories and one rune workshop, so there is a queue'],
  clubs=['Drama', 'Football', 'Wall magazine', 'Debate'],
  opp='Saturday reading table: read with younger children in the para and be known there.', else_='Any student can join the neighbourhood club\'s reading table.',
  founded=1958, upkeep='good', pupils=1400, cls=48, paying=71, fee=250, uni=('Sky blue shirt or kurta, navy trousers or salwar', '9CC4E4', '1F2F55'),
  daily=(9, 'on foot', 20, 10, 15, 75, 'steady'),
  routes=[r('open', 'Neighbourhood place', 250, places=OPEN), r('free_place', 'Free place', 0, True, 1, FREE)]),
 dict(key='lalkuthi_government', name='Lalkuthi Government School', type='government', district='north_core', area='Old north core', new=True,
  character='The best public school in the city, rebuilt as a tower of learning gardens. Demanding, crowded and proud, and no fee can open it.',
  strengths=['Demanding academic teaching', 'Debate and quizzing', 'A living library four floors high', 'Former pupils who come back to help'],
  drawbacks=['Heavy homework', 'Lift discs are full between lessons', 'Evening clubs run late'],
  clubs=['Debate', 'Quiz', 'Astronomy', 'Cricket', 'Bengali literature'],
  opp='Open case evening: every month a former pupil brings a real problem from work for students to argue over.', else_='The city library holds the same evening for all schools once a term.',
  founded=1871, upkeep='good', pupils=1800, cls=42, paying=64, fee=60, uni=('White shirt or kurta, brick-red trousers or salwar', 'F4F1E8', '9A3B2C'),
  daily=(28, 'tram and a walk', 10, 5, 15, 120, 'high'),
  routes=[r('marks', 'Marks place', 60, places='Everyone who reaches the mark.', minMarks=80),
          r('free_place', 'Access place', 0, True, 1, 'Everyone from a household with little money who reaches the mark.', minMarks=74)]),
 dict(key='sonajhuri_government', name='Sonajhuri Government High School', type='government', district='rail_yard', area='Beside the old rail yard', new=True,
  character='Bright, new and friendly. Many students are the first in their family to reach Class XI.',
  strengths=['A solar roof that powers half the neighbourhood', 'Commerce and accounts', 'Volunteering'],
  drawbacks=['The largest classes in the city', 'A crowded canteen'],
  clubs=['Student cooperative', 'Kabaddi', 'Gardening', 'First aid'],
  opp='Student cooperative shop: run a real stall with real books every week.', else_='Shops in every market take students for the same work.',
  founded=2034, upkeep='excellent', pupils=2200, cls=52, paying=66, fee=40, uni=('Pale yellow shirt or kurta, brown trousers or salwar', 'EFDf9A'.upper(), '6B4A2F'),
  daily=(32, 'electric bus', 15, 15, 10, 75, 'steady'),
  routes=[r('open', 'Open place', 40, places=OPEN), r('free_place', 'Free place', 0, True, 1, FREE)]),
 dict(key='ghatkinara_technical', name='Ghatkinara Government Technical School', type='government', district='riverfront', area='Riverfront', new=True,
  character='Real machines and real repairs, from energy looms to river boats. The dock halls hang their test rigs over the water.',
  strengths=['Rune workshops and energy looms', 'Electronics', 'Boat building', 'Links to paid work'],
  drawbacks=['A small library', 'The ferry stops in bad weather'],
  clubs=['Boat building', 'Electronics', 'Rowing', 'Radio'],
  opp='Repair bay: townspeople bring broken things every Friday and students mend them.', else_='The Nabapara repair workshop takes any student who asks.',
  founded=1949, upkeep='good', pupils=1500, cls=40, paying=63, fee=80, uni=('Grey-blue shirt or kurta, charcoal trousers or salwar', '8FA6B8', '34393F'),
  daily=(36, 'ferry and a walk', 10, 15, 20, 80, 'steady'),
  routes=[r('technical', 'Technical place', 80, places='Everyone who passes the trial.', minTechnical=60),
          r('marks', 'Marks place', 80, places='Everyone who reaches the mark.', minMarks=65),
          r('free_technical', 'Free technical place', 0, True, 1, 'Everyone from a household with little money who passes the trial.', minTechnical=60),
          r('free_marks', 'Free marks place', 0, True, 1, 'Everyone from a household with little money who reaches the mark.', minMarks=65)]),
 dict(key='purbasha_sports', name='Purbasha Sports School', type='government', district=None, area='Eastern edge of the city', new=True,
  character="The state's sports school, built as the rim of a stadium. Lessons fit around training, and nobody pays.",
  strengths=['Coaching in many sports', 'Physiotherapy', 'Free meals planned for training'],
  drawbacks=['Very early mornings', 'Tired evenings', 'Few clubs outside sport'],
  clubs=['Athletics', 'Football', 'Swimming', 'Wrestling', 'Archery'],
  opp='Open track morning: every Sunday the city\'s runners race here, students against adults.', else_='The race is open to every student in the city.',
  founded=1996, upkeep='good', pupils=1100, cls=36, paying=0, fee=0, uni=('White shirt or kurta, orange-red trousers or salwar', 'F5F3EE', 'D2502B'),
  daily=(48, 'metro and pod', 15, 15, 0, 60, 'high'),
  routes=[r('trial', 'Trial place', 0, places='Everyone who passes the trial.', minPhysical=70)]),
 dict(key='jonaki_vidyapith', name='Jonaki Vidyapith', type='government_aided', district='market_belt', area='Market belt', new=True,
  character='Seven round lantern houses about a pond, lit until eight in the evening for students who work or care for someone.',
  strengths=['Evening study', 'Counselling', 'Flexible homework for working students'],
  drawbacks=['The laboratories are small and shared', 'Little space for big matches'],
  clubs=['Evening study circle', 'Choir', 'Carrom', 'Sewing and repair'],
  opp='Night kitchen: cook and eat together on Thursdays, then study until eight.', else_='The community hall kitchen runs the same evening.',
  founded=1937, upkeep='fair', pupils=1250, cls=46, paying=58, fee=300, uni=('Mint shirt or kurta, dark green trousers or salwar', 'A9D8C0', '1F4D3A'),
  daily=(18, 'electric bus', 25, 5, 20, 60, 'low'),
  routes=[r('open', 'Open place', 300, places=OPEN), r('free_place', 'Free place', 0, True, 1, FREE)]),
 dict(key='chhobighar_arts', name='Chhobighar School of Arts', type='private_budget', district='north_core', area='Old north core, by the canal', new=True,
  character='Painters, musicians and light builders. The folded shells change colour with the show, and they are never quiet.',
  strengths=['Painting and sculpture', 'Music', 'Theatre and set design', 'Public exhibitions'],
  drawbacks=['Small science groups', 'Equipment depends on donations'],
  clubs=['Theatre', 'Band', 'Printmaking', 'Film'],
  opp='First-Friday show: a new public show every month, built and lit by students.', else_='Shows take painters, builders and musicians from any school.',
  founded=1984, upkeep='good', pupils=900, cls=28, paying=57, fee=3200, uni=('White kurta or shirt, indigo trousers or salwar, ochre sash', 'F7F5F0', '33407A'),
  daily=(26, 'tram', 15, 5, 15, 80, 'steady'),
  routes=[r('trial', 'Trial place', 3200, places='Everyone who passes the trial and can pay.', minCreative=55),
          r('bursary', 'Bursary', 1200, True, 2, 'About a third of the pupils.', minCreative=70),
          r('scholarship', 'Full scholarship', 0, True, 1, FEW, minCreative=85)]),
 dict(key='surjamukhi_academy', name='Surjamukhi Academy', type='private_budget', district='apartment_belt', area='Apartment belt', new=True,
  character='Orderly, bright and ambitious for its price. Its shades open and close with the sun.',
  strengths=['Examination practice', 'English', 'Computing'],
  drawbacks=['Many tests', 'Little free time'],
  clubs=['Coding', 'Spelling and speech', 'Badminton', 'Chess'],
  opp='Practice interview week: strangers from offices interview every student once a term.', else_='The apartment belt employment office offers the same to anyone aged 16.',
  founded=2011, upkeep='good', pupils=1600, cls=38, paying=84, fee=1500, uni=('Cream shirt or kurta, leaf-green trousers or salwar, yellow tie', 'F3EBD3', '3F7A3A'),
  daily=(34, 'metro', 10, 10, 15, 100, 'high'),
  routes=[r('paying', 'Ordinary place', 1500, places='Everyone who can pay.'),
          r('bursary', 'Bursary', 300, True, 1, 'About one class in ten.', minMarks=62),
          r('scholarship', 'Full scholarship', 0, True, 1, FEW, minMarks=74)]),
 dict(key='anweshan_science', name='Anweshan Science School', type='residential_academy', district=None, area='Southern edge of the city', new=True,
  character='A school that behaves like a research institute, on one great ring with a particle of light running round it.',
  strengths=['Physics and mathematics', 'Robotics', 'An observatory'],
  drawbacks=['The heaviest homework', 'Far from home for day pupils'],
  clubs=['Robotics', 'Observatory', 'Mathematics circle', 'Model rockets'],
  opp='Observatory nights: a clear-sky rota on the big telescope.', else_='The observatory opens to every school on one night a month.',
  founded=2019, upkeep='excellent', pupils=1100, cls=26, paying=61, fee=9000, uni=('White shirt or kurta, graphite trousers or salwar, cyan trim', 'F6F7F8', '3C4147'),
  daily=(55, 'metro and pod', 0, 0, 10, 130, 'very_high'),
  routes=[r('paying', 'Marks place', 9000, places='Everyone who reaches the mark and can pay.', minMarks=78),
          r('bursary', 'Young engineer bursary', 2000, True, 2, 'About one class in ten.', minMarks=80, minTechnical=60),
          r('scholarship', 'Full scholarship', 0, True, 3, 'About a quarter of the pupils.', minMarks=86)]),
 dict(key='shalbon_heights', name='Shalbon Heights School', type='private_premium', district='apartment_belt', area='Eastern apartment belt', new=False,
  character='Timber and glass tree-houses joined by bridges in a private sal wood. Polished and well staffed.',
  strengths=['Small groups', 'Languages', 'Swimming', 'Music'],
  drawbacks=['Parents expect results', 'Money shows'],
  clubs=['Swimming', 'Model assembly', 'Orchestra', 'Forest watch'],
  opp='Model assembly: students run a mock city council that the real one sometimes answers.', else_='The council gallery and youth seat are open to any school.',
  founded=2006, upkeep='excellent', pupils=1800, cls=28, paying=81, fee=24000, uni=('White shirt or kurta, forest-green trousers or salwar', 'F7F7F2', '24503A'),
  daily=(42, 'school pod', 5, 5, 5, 110, 'high'),
  routes=[r('paying', 'Ordinary place', 24000, places='Everyone who reaches the mark and can pay.', minMarks=60),
          r('bursary', 'Bursary', 8000, True, 3, 'About one class in ten.', minMarks=84),
          r('merit', 'Merit scholarship', 0, True, 2, FEW, minMarks=88),
          r('sports', 'Sports scholarship', 0, True, 3, FEW, minPhysical=88)]),
 dict(key='dighirpar_international', name='Dighirpar International School', type='private_premium', district=None, area='South-eastern lakes, at the edge of the city', new=True,
  character='Teachers and students from many countries, on terraces that step into the school\'s own lake.',
  strengths=['Rowing and sailing', 'Languages', 'Exchange terms', 'Film and media'],
  drawbacks=['A long pod ride', 'Friends live far apart'],
  clubs=['Rowing', 'Exchange society', 'News studio', 'Climbing'],
  opp='News studio: a weekly programme with partner schools in other countries.', else_='A public media centre lends studio time to any student.',
  founded=2015, upkeep='excellent', pupils=1500, cls=22, paying=91, fee=45000, uni=('Pale grey shirt or kurta, teal trousers or salwar', 'D9DDDF', '1F6F74'),
  daily=(58, 'school pod', 0, 0, 0, 100, 'high'),
  routes=[r('paying', 'Ordinary place', 45000, places='Most places, for families who can pay.', minMarks=55),
          r('merit', 'Merit scholarship', 0, True, 3, FEW, minMarks=90),
          r('sports', 'Sports scholarship', 0, True, 3, FEW, minPhysical=92),
          r('arts', 'Arts scholarship', 0, True, 3, FEW, minCreative=100)]),
 dict(key='rajhansa_house', name='Rajhansa House School', type='private_premium', district=None, area='Far eastern edge of the city', new=True,
  character='White halls float like swan wings over still water. Four Houses, formal manners; most families here have known money for a long time.',
  strengths=['Very small classes', 'Riding', 'Student leadership', 'Formal events'],
  drawbacks=['A closed circle', 'Constant pressure to belong', 'The longest ride home'],
  clubs=['Riding', 'House council', 'String quartet', 'Fencing'],
  opp='House council: each House spends a real budget and answers for it in public.', else_='The Sonajhuri cooperative and the neighbourhood club also spend real money and answer for it.',
  founded=1988, upkeep='excellent', pupils=1000, cls=18, paying=95, fee=60000, uni=('Ivory shirt or kurta, midnight-blue trousers or salwar, gold trim', 'F6F0DF', '18213F'),
  daily=(66, 'school pod', 0, 0, 0, 110, 'very_high'),
  routes=[r('paying', 'House place', 60000, places='Almost every place, for families who can pay.'),
          r('merit', 'Founders\' scholarship', 0, True, 3, 'A handful each year.', minMarks=92),
          r('sports', 'Sports scholarship', 0, True, 3, 'A handful each year.', minPhysical=94)]),
]

def write(path, data):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

os.makedirs(C + 'school_profile', exist_ok=True)
for n, s in enumerate(S, 1):
    inst = 'institution.' + s['key']
    if s['new']:
        d = {'type': 'institution', 'id': inst, 'name': s['name'], 'kind': 'school', 'schoolType': 'school_type.' + s['type'],
             'stages': ['stage.secondary', 'stage.higher_secondary'], 'city': 'city.kolkata'}
        if s['district']: d['district'] = 'district.kolkata.' + s['district']
        d['tutorialDungeon'] = True
        write(C + 'institution/' + inst + '.json', d)
    t = s['daily']
    write(C + 'school_profile/school_profile.' + s['key'] + '.json', {
        'type': 'school_profile', 'id': 'school_profile.' + s['key'], 'institution': inst, 'order': n, 'area': s['area'],
        'character': s['character'], 'strengths': s['strengths'], 'drawbacks': s['drawbacks'], 'clubs': s['clubs'],
        'opportunity': s['opp'], 'opportunityElsewhere': s['else_'], 'founded': s['founded'], 'upkeep': s['upkeep'],
        'pupils': s['pupils'], 'classSize': s['cls'], 'feePayingPercent': s['paying'], 'monthlyFeeRupees': s['fee'],
        'uniform': {'description': s['uni'][0], 'main': s['uni'][1], 'second': s['uni'][2]},
        'daily': {'travelMinutes': t[0], 'travelBy': t[1], 'laboratoryWaitMinutes': t[2], 'libraryWaitMinutes': t[3],
                  'sportsWaitMinutes': t[4], 'homeworkMinutes': t[5], 'pressure': t[6]},
        'routes': s['routes'], 'timetableFrom': 'institution.nabapara_vidyalaya'})

for name, amount in (('institutional_care', 0), ('precarious', 400), ('working', 2500), ('middle', 10000), ('comfortable', 65000)):
    p = C + 'stratum/stratum.' + name + '.json'
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw
    d = json.loads(raw); d['monthlySchoolBudgetRupees'] = amount
    text = json.dumps(d, ensure_ascii=False, indent=2) + '\n'
    open(p, 'wb').write((text.replace('\n', '\r\n') if crlf else text).encode('utf-8'))
