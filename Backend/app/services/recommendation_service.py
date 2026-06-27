from sqlalchemy.orm import Session
from app.database.models import Song
from app.services.emotion_service import emotion_service
from app.services.ranking_service import ranking_service
from typing import List, Tuple

# Mapping of categories and vibes to search query strings
CATEGORY_VIBE_QUERIES = {
    "Anime": {
        "romantic_yearning": "anime love romance your name sweet spark",
        "late_night_feels": "anime late night calm quiet lofi study chill rain",
        "main_character_energy": "anime opening heroic hype action fight battle epic power",
        "heartbreak_healing": "anime sad cry silent voice emotional heartbreak tears",
        "escapism_daydreaming": "anime fantasy dream float clouds landscape visual sky",
        "chaotic_energy": "anime wild crazy energetic speed up chaos gaming",
        "generic": "anime ost animation soundtrack theme"
    },
    "Bollywood": {
        "romantic_yearning": "bollywood love romance romantic tum se hi ishq dil",
        "late_night_feels": "bollywood late night slow lofi soft quiet calm",
        "main_character_energy": "bollywood hero entry energetic dance mass power confidence apna time",
        "heartbreak_healing": "bollywood sad breakup heartbreak crying pain hurt channa mereya",
        "escapism_daydreaming": "bollywood travel road trip dream aesthetic sufi kun faya",
        "chaotic_energy": "bollywood dance party dhol high energy active wild naatu",
        "generic": "bollywood song music movie hits"
    },
    "Chill": {
        "romantic_yearning": "chill romantic love vibe cozy warm slow",
        "late_night_feels": "chill late night sleep quiet relax dream soft midnight city",
        "main_character_energy": "chill confident smooth cool aesthetic vibe stylish confidence",
        "heartbreak_healing": "chill sad lonely healing calm recovery quiet",
        "escapism_daydreaming": "chill ambient dream float space clouds relaxation",
        "chaotic_energy": "chill upbeat bounce future bass electronic positive groove",
        "generic": "chill lofi lounge relax ambient background"
    },
    "Classical": {
        "romantic_yearning": "classical romantic violin piano love sweet concerto",
        "late_night_feels": "classical nocturnal piano nocturne sleep moonlight calm",
        "main_character_energy": "classical epic orchestral powerful intense symphony grand",
        "heartbreak_healing": "classical melancholic sad adagio requiem mourning",
        "escapism_daydreaming": "classical dreamlike debussy clair de lune impressionist airy",
        "chaotic_energy": "classical fast prestissimo energetic vivace intense storm",
        "generic": "classical instrumental orchestra piano violin"
    },
    "Folk & Acoustic": {
        "romantic_yearning": "acoustic romantic love folk sweet guitar ballad valamiya",
        "late_night_feels": "acoustic night quiet campfire soft gentle guitar",
        "main_character_energy": "folk uplifting happy confident stomp clap whistle active",
        "heartbreak_healing": "acoustic sad crying heartbreak guitar raw emotional pain",
        "escapism_daydreaming": "folk nature wanderlust road trip dream escape forest",
        "chaotic_energy": "folk fast banjo lively dynamic stomp wild speed",
        "generic": "folk acoustic guitar singer songwriter traditional"
    },
    "Hip-Hop": {
        "romantic_yearning": "hiphop rap love romantic rnb melodic smooth",
        "late_night_feels": "hiphop late night chill rap slow vibe relaxing midnight",
        "main_character_energy": "hiphop hype trap boss hard confident lose yourself workout power",
        "heartbreak_healing": "hiphop sad emo rap heartbreak pain lucid dreams",
        "escapism_daydreaming": "hiphop chill lofi rap cloud rap trippy floating",
        "chaotic_energy": "hiphop fast aggressive rage energetic club bounce trap",
        "generic": "hiphop rap trap beats instrumental hip hop"
    },
    "Indie": {
        "romantic_yearning": "indie romantic love sweet dream pop crush valamiya",
        "late_night_feels": "indie night calm mellow quiet bedroom pop soft sleep",
        "main_character_energy": "indie rock energetic confident uplifting hype passion",
        "heartbreak_healing": "indie sad heartbreak crying lonely acoustic healing",
        "escapism_daydreaming": "indie dream pop float surreal headspace sky intro",
        "chaotic_energy": "indie post punk fast chaotic wild raw energy kar kar gillo",
        "generic": "indie pop rock alternative singer songwriter"
    },
    "Jazz": {
        "romantic_yearning": "jazz romantic love smooth sax ballad lounge swing",
        "late_night_feels": "jazz late night blue quiet trumpet sleep midnight cool",
        "main_character_energy": "jazz swing upbeat confident big band energetic brass",
        "heartbreak_healing": "jazz melancholic slow blues heartbreak sad piano trumpet",
        "escapism_daydreaming": "jazz fusion cosmic abstract ambient cool float",
        "chaotic_energy": "jazz bebop fast chaotic improvisation energetic complex brass",
        "generic": "jazz classic instrumental standards swing trumpet"
    },
    "K-Pop": {
        "romantic_yearning": "kpop romantic love sweet cute pop melody girl group",
        "late_night_feels": "kpop late night chill smooth R&B quiet voice",
        "main_character_energy": "kpop dance hype energetic powerful comeback boss slay style",
        "heartbreak_healing": "kpop sad emotional ballad tear heartbreak vocals",
        "escapism_daydreaming": "kpop fantasy ethereal synthwave dream concept",
        "chaotic_energy": "kpop fast noise music chaotic party crazy dance performance",
        "generic": "kpop pop korean dance music hits"
    },
    "Latin": {
        "romantic_yearning": "latin romantic reggaeton love bachata sweet suave",
        "late_night_feels": "latin late night chill slow groove bolero romantic",
        "main_character_energy": "latin energetic boss powerful motivation fire dynamic bold",
        "heartbreak_healing": "latin sad heartbroken acoustic guitar ballad emotional",
        "escapism_daydreaming": "latin tropical dream beach relax lounge float acoustic",
        "chaotic_energy": "latin party dance energetic salsa merengue fast wild club",
        "generic": "latin reggaeton pop music dance track"
    },
    "Lo-fi": {
        "romantic_yearning": "lofi love romantic sweet cozy warm beats chillhop",
        "late_night_feels": "lofi late night 3am sleep rain quiet bedroom night owls",
        "main_character_energy": "lofi study calm focus concentrate work progress productive",
        "heartbreak_healing": "lofi sad crying heartbreak lonely nostalgic vintage pain",
        "escapism_daydreaming": "lofi space dream float clouds ethereal ambient lofi rain",
        "chaotic_energy": "lofi electronic chillhop upbeat positive groove jazzy",
        "generic": "lofi study beats chillhop background relax cozy"
    },
    "Metal": {
        "romantic_yearning": "metal power ballad romantic rock love emotional",
        "late_night_feels": "metal atmospheric black dark ambient doom heavy drone",
        "main_character_energy": "metal aggressive heavy powerful boss gym motivation riffs headbang",
        "heartbreak_healing": "metal melancholic sad emotional dark acoustic doom",
        "escapism_daydreaming": "metal progressive instrumental fantasy symphonic dream space",
        "chaotic_energy": "metal thrash death chaotic fast shredding breakdown wild scream",
        "generic": "metal heavy rock music guitar riff"
    },
    "Pop": {
        "romantic_yearning": "pop romantic love sweet crush cute perfect adiye",
        "late_night_feels": "pop late night chill smooth quiet slow ghalat fehmi",
        "main_character_energy": "pop superstar energetic confident dance hype anthem starboy",
        "heartbreak_healing": "pop sad emotional heartbreak breakup crying ballad someone like you mann mera po nee po",
        "escapism_daydreaming": "pop synthpop dream aesthetic float light space synth",
        "chaotic_energy": "pop fast club dance party wild hyperpop loud active",
        "generic": "pop hit charting vocal radio mainstream"
    },
    "Rock": {
        "romantic_yearning": "rock love ballad classic romantic acoustic sweet yellow",
        "late_night_feels": "rock midnight slow dark blues classic grunge guitar",
        "main_character_energy": "rock stadium anthem energetic power heavy riffs workout motivation eye of the tiger",
        "heartbreak_healing": "rock sad emotional heartbreak crying ballad acoustic fix you",
        "escapism_daydreaming": "rock psychedelic space dream float progressive experimental",
        "chaotic_energy": "rock fast punk chaotic wild aggressive raw energy welcome to the jungle bones",
        "generic": "rock classic alternative modern electric guitar"
    },
    "Trending": {
        "romantic_yearning": "trending popular romantic love viral song love",
        "late_night_feels": "trending late night chill slow viral aesthetic lo-fi pasoori",
        "main_character_energy": "trending hype energetic club banger viral dynamic boss tiktok brown munde",
        "heartbreak_healing": "trending sad emotional heartbreak crying breakup hits",
        "escapism_daydreaming": "trending ambient dream float viral lofi space rain",
        "chaotic_energy": "trending hyper active fast chaotic electronic dance party animals",
        "generic": "trending hits charts viral pop music top hits"
    }
}


class RecommendationService:
    def predict_vibe(self, text: str) -> Tuple[str, float]:
        """
        Predicts the emotional vibe and confidence from input text using the ML model.
        """
        return emotion_service.predict_vibe(text)

    def build_search_queries(self, vibe: str, categories: List[str]) -> List[str]:
        """
        Generates search queries based on categories and predicted vibe.
        """
        queries = []
        for category in categories:
            cat_queries = CATEGORY_VIBE_QUERIES.get(category)
            if cat_queries:
                query = cat_queries.get(vibe, cat_queries.get("generic", ""))
            else:
                query = ""
            queries.append(query)
        return queries

    def fetch_recommendations(
        self,
        db: Session,
        queries: List[str],
        categories: List[str],
        vibe: str
    ) -> List[Song]:
        """
        Retrieves candidate songs from the database for the selected categories.
        If a category does not have songs matching the predicted vibe, it falls back
        to all songs in that category (generic category matching).
        """
        candidates = []
        for category in categories:
            # Query category + vibe
            songs = db.query(Song).filter(Song.category == category, Song.vibe == vibe).all()
            if not songs:
                # Fallback: Query category
                songs = db.query(Song).filter(Song.category == category).all()
            candidates.extend(songs)
        return candidates

    def rank_results(
        self,
        db: Session,
        songs: List[Song],
        user_id: int
    ) -> List[dict]:
        """
        Ranks candidate songs using the independent ranking service.
        """
        return ranking_service.rank_songs(db=db, songs=songs, user_id=user_id)

    def get_recommendations(
        self,
        db: Session,
        moodText: str,
        categories: List[str],
        user_id: int = 1
    ) -> Tuple[str, List[dict]]:
        """
        Coordinates the category-based recommendation pipeline:
        1. Emotion prediction
        2. Query building
        3. Recommendation retrieval
        4. Personalization ranking
        """
        vibe, _ = self.predict_vibe(moodText)
        queries = self.build_search_queries(vibe, categories)
        candidates = self.fetch_recommendations(db, queries, categories, vibe)
        ranked_songs = self.rank_results(db, candidates, user_id)
        return vibe, ranked_songs


recommendation_service = RecommendationService()
