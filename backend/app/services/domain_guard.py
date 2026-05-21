"""Domain enforcement - ensures all queries are AOT-related."""
from typing import List, Tuple
from app.models.schemas import DomainCheckResult
from app.core.prompts import DOMAIN_REJECTION, REJECTION_BY_LANG, GREETING_BY_LANG
from app.utils.language import detect_language

AOT_KEYWORDS = [
    "aot", "academy of technology", "aot kolkata",
    "b.tech", "btech", "m.tech", "mtech", "mca", "mba",
    "computer science", "cse", "electronics", "ece", "electrical", "ee",
    "mechanical", "me", "civil", "engineering",
    "ai", "ml", "artificial intelligence", "machine learning",
    "data science", "cyber security", "cloud computing",
    "admission", "admissions", "admit", "enroll", "enrollment",
    "registration", "counseling", "wbjee", "jee main", "rank",
    "eligibility", "qualify", "seat", "quota", "lateral entry",
    "fee", "fees", "tuition", "scholarship", "financial aid",
    "syllabus", "curriculum", "course", "courses", "subject", "subjects",
    "semester", "exam", "examination", "result", "grade", "cgpa", "sgpa",
    "attendance", "lecture", "lab", "practical", "theory", "tutorial",
    "academic calendar", "schedule", "timetable",
    "faculty", "professor", "teacher", "hod", "head of department",
    "principal", "director", "dean", "staff", "lecturer",
    "placement", "placements", "job", "career", "recruit", "recruitment",
    "company", "companies", "package", "ctc", "salary", "offer",
    "internship", "intern", "training", "campus interview",
    "tcs", "infosys", "wipro", "cognizant", "accenture", "amazon",
    "campus", "hostel", "dormitory", "mess", "canteen", "cafeteria",
    "library", "laboratory", "sports", "gym", "auditorium",
    "club", "event", "fest", "techfest", "cultural", "activity",
    "kolkata", "west bengal", "hooghly", "adisaptagram",
    "brochure", "prospectus", "notice", "circular", "announcement",
    "download", "pdf", "document", "certificate", "degree",
    "research", "project", "publication", "journal", "conference",
    "phd", "doctorate", "innovation", "patent",
    "wifi", "transport", "bus", "parking", "medical", "health",
    "contact", "email", "phone", "address", "website", "portal",
    "aicte", "ugc", "wbut", "makaut", "nba", "naac", "ranking",
    "how to apply", "application", "deadline", "last date",
    "documents required", "verification", "id card",
]


class DomainGuard:
    def __init__(self, keywords: List[str] = None):
        self.keywords = set(keywords or AOT_KEYWORDS)
        self._keyword_lower = [kw.lower() for kw in self.keywords]

    def check_domain_relevance(self, query: str) -> "DomainCheckResult":
        from app.models.schemas import DomainCheckResult
        lang = detect_language(query)

        # Non-English: skip the English keyword filter; semantic similarity
        # in rag_service.is_aot_related_with_semantic will decide.
        if lang != "en":
            return DomainCheckResult(is_aot_related=True, confidence=0.5,
                                     matched_keywords=[])

        query_lower = query.lower()
        matched_keywords = [kw for kw in self._keyword_lower if kw in query_lower]

        if matched_keywords:
            confidence = min(len(matched_keywords) * 0.2 + 0.3, 1.0)
            return DomainCheckResult(is_aot_related=True, confidence=confidence,
                                     matched_keywords=matched_keywords)

        return DomainCheckResult(
            is_aot_related=False, confidence=0.9, matched_keywords=[],
            rejection_message=REJECTION_BY_LANG.get(lang, DOMAIN_REJECTION),
        )

    def enforce_domain(self, query: str) -> Tuple[bool, str]:
        result = self.check_domain_relevance(query)
        if result.is_aot_related:
            return True, query
        return False, result.rejection_message

    def is_greeting(self, query: str) -> bool:
        greetings = [
            "hi", "hello", "hey", "good morning", "good afternoon",
            "good evening", "greetings", "howdy",
            # Hindi
            "नमस्ते", "नमस्कार", "हैलो",
            # Bengali
            "নমস্কার", "হ্যালো", "হাই",
        ]
        q = query.strip().lower()
        return any(g.lower() == q or q.startswith(f"{g.lower()} ") for g in greetings)

    def get_greeting_response(self, query: str = "") -> str:
        lang = detect_language(query) if query else "en"
        return GREETING_BY_LANG.get(lang, GREETING_BY_LANG["en"])

    def get_rejection_response(self, query: str = "") -> str:
        lang = detect_language(query) if query else "en"
        return REJECTION_BY_LANG.get(lang, DOMAIN_REJECTION)


_domain_guard: DomainGuard = None


def get_domain_guard() -> DomainGuard:
    global _domain_guard
    if _domain_guard is None:
        _domain_guard = DomainGuard()
    return _domain_guard
