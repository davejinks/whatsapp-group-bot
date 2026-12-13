# Everyday topics, used for EASY questions
MAIN_TOPICS = [
    "the FIFA World Cup",
    "the UEFA Champions League",
    "the Premier League",
    "La Liga and Spanish football",
    "African football and AFCON",
    "Nigeria and the Super Eagles",
    "Nigeria at the World Cup",
    "African players in European football",
    "legendary players",
    "famous managers",
    "Ballon d'Or history",
    "famous football finals",
    "football records and milestones",
    "iconic goals",
    "football rivalries",
    "football club nicknames",
    "football rules",
    "football positions",
]

# ---- All topics, used for MEDIUM and HARD questions ----

COMPETITIONS = [
    "the FIFA World Cup",
    "the UEFA Champions League",
    "the Premier League",
    "Premier League history",
    "FA Cup history",
    "La Liga and Spanish football",
    "Serie A and Italian football",
    "Bundesliga and German football",
    "Ligue 1 and French football",
    "European Championship (EURO)",
    "UEFA Europa League",
    "UEFA Conference League",
    "Club World Cup",
    "Copa America",
    "international football tournaments",
    "football competitions and trophies",
    "World Cup host countries",
]

REGIONS = [
    "European football history",
    "South American football",
    "Brazilian football",
    "Argentine football",
    "North American football",
    "Asian football",
    "women's football",
    "women's World Cup",
    "women's Champions League",
]

NIGERIA_AND_AFRICA = [
    "African football and AFCON",
    "Nigeria and the Super Eagles",
    "Super Eagles history",
    "Super Falcons",
    "Nigeria at the World Cup",
    "Nigeria at AFCON",
    "Nigerian football history",
    "Nigerian football legends",
    "Nigerian club football",
    "other African national teams",
    "African football legends",
    "African players in European football",
    "African club football",
    "CAF Champions League",
]

PLAYERS = [
    "legendary players",
    "greatest goalkeepers",
    "famous defenders",
    "famous midfielders",
    "famous forwards and strikers",
    "wonderkids and young talents",
    "youngest and oldest players",
    "football captains",
    "one-club legends",
    "footballers who played for multiple clubs",
    "players who won trophies with multiple clubs",
    "football brothers and families",
    "football father-and-son stories",
    "academy and youth football",
]

MANAGERS_AND_TACTICS = [
    "famous managers",
    "football tactics and formations",
    "tactical innovations",
    "famous tactical systems",
    "football managers' nicknames",
]

RECORDS_AND_AWARDS = [
    "football records and milestones",
    "goal-scoring records",
    "assist records",
    "club records",
    "national team records",
    "fastest goals",
    "biggest wins",
    "transfer records",
    "football firsts",
    "individual player awards",
    "Ballon d'Or history",
    "Golden Boot winners",
    "Golden Ball winners",
    "FIFA awards",
]

MATCHES_AND_MOMENTS = [
    "famous football finals",
    "Champions League finals",
    "historic football matches",
    "iconic goals",
    "iconic celebrations",
    "football comebacks",
    "penalty shootouts",
    "famous goalkeeper moments",
    "famous football partnerships",
    "famous attacking trios",
    "famous defensive partnerships",
    "controversial football moments",
    "famous football scandals",
    "memorable red cards",
    "famous refereeing decisions",
]

CLUBS_AND_PLACES = [
    "English football clubs",
    "Spanish football clubs",
    "Italian football clubs",
    "German football clubs",
    "French football clubs",
    "famous transfers",
    "football rivalries",
    "derbies around the world",
    "football club nicknames",
    "football clubs and their cities",
    "football clubs and their countries",
    "football geography",
    "famous stadiums",
]

GAME_AND_RULES = [
    "football rules",
    "football positions",
    "offside and other laws",
    "VAR and refereeing",
    "goal-line technology",
    "football terminology",
    "football history",
    "origins of modern football",
]

# Fun but niche: the AI is more likely to get these wrong.
# If a topic keeps giving bad questions, delete its line.
FUN_TOPICS = [
    "football slang and expressions",
    "football club badges and colors",
    "football club anthems",
    "football chants",
    "football kits",
    "historic football kits",
    "football shirt numbers",
    "football boots and equipment",
    "stadium history",
    "World Cup mascots",
    "World Cup opening and closing ceremonies",
    "famous football commentators",
    "football in popular culture",
    "football movies and documentaries",
    "football myths and facts",
]

TOPICS = (
    COMPETITIONS
    + REGIONS
    + NIGERIA_AND_AFRICA
    + PLAYERS
    + MANAGERS_AND_TACTICS
    + RECORDS_AND_AWARDS
    + MATCHES_AND_MOMENTS
    + CLUBS_AND_PLACES
    + GAME_AND_RULES
    + FUN_TOPICS
)

# ---- Angles: force variety so the AI doesn't keep returning the same famous facts ----

BIG_COUNTRIES = [
    "Brazil", "Germany", "Argentina", "Italy", "France",
    "Spain", "England", "Netherlands", "Portugal", "Nigeria",
]

COUNTRIES = BIG_COUNTRIES + [
    "Uruguay", "Ghana", "Cameroon", "Senegal", "Ivory Coast", "Egypt",
    "Morocco", "Algeria", "South Africa", "Tunisia", "Zambia", "Mexico",
    "the USA", "Japan", "South Korea", "Australia", "Saudi Arabia",
    "Croatia", "Belgium", "Sweden", "Denmark", "Norway", "Scotland",
    "Wales", "Ireland", "Switzerland", "Austria", "Greece", "Turkey",
    "Poland", "Hungary", "Czech Republic", "Serbia", "Russia",
    "Colombia", "Chile", "Peru", "Ecuador",
]

BIG_CLUBS = [
    "Real Madrid", "Barcelona", "Manchester United", "Liverpool", "Arsenal",
    "Chelsea", "Manchester City", "Bayern Munich", "Juventus", "AC Milan",
    "Inter Milan", "Paris Saint-Germain",
]

CLUBS = BIG_CLUBS + [
    "Ajax", "Atletico Madrid", "Borussia Dortmund", "Tottenham", "Napoli",
    "Benfica", "Porto", "Celtic", "Rangers", "Marseille", "Lyon", "Roma",
    "Valencia", "Sevilla", "Leeds United", "Newcastle United", "Everton",
    "West Ham", "Aston Villa", "Nottingham Forest", "Al Ahly", "Enyimba",
    "Mamelodi Sundowns", "TP Mazembe", "Boca Juniors", "River Plate",
    "Flamengo", "Santos",
]

RECENT_DECADES = ["the 1990s", "the 2000s", "the 2010s"]

DECADES = [
    "the 1930s", "the 1940s", "the 1950s", "the 1960s", "the 1970s",
    "the 1980s",
] + RECENT_DECADES

QUESTION_STYLES = [
    "a 'Who' question",
    "a 'Which club' question",
    "a 'Which country' question",
    "an 'In which year' question",
    "a 'How many' question",
    "a 'Which player' question",
    "a 'Where' question about a city or stadium",
]