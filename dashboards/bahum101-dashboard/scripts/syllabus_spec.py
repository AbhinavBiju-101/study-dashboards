# Syllabus spec for BAHUM101 India Studies (L-T-P-C 1-0-0-1)
# Module 1 only for now. Items tagged extra=True are NOT named in the syllabus line;
# they are added for textbook-style depth and context.

COURSE = {
    "code": "BAHUM101",
    "title": "India Studies",
    "ltpc": "1 0 0 1",
    "evaluation": "Quiz and FAT",
    "syllabus_version": "1.0",
}

MODULES = [
    {
        "n": 1,
        "key": "m1",
        "title": "Traditional Knowledge, Culture & Civilization",
        "short": "Traditional Knowledge",
        "hours": 3,
        "color": "#9a3412",
        "scope": "full",
        "syllabus": (
            "Traditional Knowledge: definition, nature, characteristics, scope and importance - "
            "Kinds of traditional knowledge: Vedas, Upanishads, Sastras - Traditional knowledge vs. "
            "Indigenous knowledge vs. Western knowledge - Introduction to culture and civilization - "
            "Features of Indian culture."
        ),
        "topics": [
            {
                "id": "m1-tk",
                "title": "Traditional Knowledge: Definition, Nature, Characteristics, Scope and Importance",
                "summary": "What traditional knowledge (TK) is, how it is passed on, what it covers and why it still matters.",
                "subtopics": [
                    ("what-is-knowledge", "What is knowledge? Data, information, knowledge, wisdom", True,
                     "The ladder from raw data to wisdom, and the Indian idea of pramanas (valid means of knowing)."),
                    ("definition", "Defining traditional knowledge", False,
                     "Working definitions from WIPO, CBD and Indian usage; the key words inside any definition."),
                    ("nature", "Nature of traditional knowledge", False,
                     "Oral and written, collective, holistic, experiential, dynamic and tied to place and community."),
                    ("characteristics", "Characteristics of traditional knowledge", False,
                     "The defining features, each with an example, plus the common wrong beliefs about them."),
                    ("scope", "Scope of traditional knowledge", False,
                     "The fields it spans: agriculture, medicine, water, architecture, crafts, arts, ecology, governance."),
                    ("importance", "Importance of traditional knowledge", False,
                     "Cultural, economic, ecological, health and sustainability reasons it matters today."),
                    ("protection", "Protecting traditional knowledge: biopiracy, TKDL, GI and Nagoya", True,
                     "Turmeric, neem and basmati disputes; India's TKDL, the Biological Diversity Act and benefit sharing."),
                ],
            },
            {
                "id": "m1-kinds",
                "title": "Kinds of Traditional Knowledge: Vedas, Upanishads, Sastras",
                "summary": "The major textual streams of Indian traditional knowledge and how they relate to each other.",
                "subtopics": [
                    ("classification", "A map of the kinds: Shruti, Smriti and living traditions", True,
                     "One overview tree that places every text family covered in this topic."),
                    ("vedas", "The four Vedas", False,
                     "Rig, Yajur, Sama and Atharva: contents, character and what each is used for."),
                    ("veda-structure", "Inside a Veda: Samhita, Brahmana, Aranyaka, Upanishad", True,
                     "The four layers of each Veda, from hymns to ritual manuals to philosophy."),
                    ("vedangas", "The Vedangas: six limbs for understanding the Vedas", True,
                     "Phonetics, ritual, grammar, etymology, metre and astronomy as support sciences."),
                    ("upanishads", "The Upanishads", False,
                     "What the word means, the principal Upanishads, and the shift from ritual to inquiry."),
                    ("upanishad-ideas", "Central ideas of the Upanishads", True,
                     "Atman, Brahman, the mahavakyas, karma, samsara and moksha."),
                    ("shastras", "Sastras: systematic treatises", False,
                     "What a sastra is, its major families, and how it differs from Shruti."),
                    ("upavedas", "Upavedas and applied sciences", True,
                     "Ayurveda, Dhanurveda, Gandharvaveda and Sthapatyaveda as applied knowledge streams."),
                    ("darshanas", "The six darshanas and other schools of thought", True,
                     "Nyaya, Vaisheshika, Samkhya, Yoga, Mimamsa, Vedanta, plus Charvaka, Jain and Buddhist schools."),
                    ("itihasa-purana", "Itihasa and Purana: epics, Puranas and the Gita", True,
                     "Ramayana, Mahabharata, the Puranas and how stories carry knowledge to ordinary people."),
                    ("living-traditions", "Living and oral traditions beyond the texts", True,
                     "Folk, tribal, artisan and household knowledge that never entered a manuscript."),
                ],
            },
            {
                "id": "m1-compare",
                "title": "Traditional vs. Indigenous vs. Western Knowledge",
                "summary": "Three overlapping ways of knowing, compared on source, method, validation and use.",
                "subtopics": [
                    ("indigenous", "Indigenous knowledge", False,
                     "Place-based knowledge of a people living in close relation with their land."),
                    ("traditional", "Traditional knowledge and how it relates to indigenous knowledge", False,
                     "Why the two terms overlap, and where they differ."),
                    ("western", "Western (modern scientific) knowledge", False,
                     "Its method, institutions, strengths and limits."),
                    ("comparison", "Side-by-side comparison", False,
                     "A full table across source, transmission, validation, scale, worldview and use."),
                    ("case-studies", "Case studies: where the systems met", True,
                     "Willow and aspirin, artemisinin, the Kani tribe's Arogyapacha and Jeevani."),
                    ("integration", "Dialogue and integration: consent, credit and benefit sharing", True,
                     "How the three can be combined responsibly instead of one dismissing another."),
                ],
            },
            {
                "id": "m1-culture",
                "title": "Introduction to Culture and Civilization",
                "summary": "The meaning of culture and civilization, how they differ, and how Indian civilization unfolded.",
                "subtopics": [
                    ("culture-meaning", "Meaning of culture", False,
                     "Culture as the shared way of life: ideas, values, customs and objects."),
                    ("civilization-meaning", "Meaning of civilization", False,
                     "Cities, writing, specialised work, trade and state organisation."),
                    ("difference", "Culture versus civilization", False,
                     "Inner and outer, how the two interact, and why the terms are not opposites."),
                    ("elements", "Elements of culture", True,
                     "Material and non-material culture; values, norms, beliefs, symbols, language."),
                    ("dynamics", "How cultures change: diffusion, acculturation, assimilation", True,
                     "Why no living culture is frozen, with Indian illustrations."),
                    ("timeline", "A timeline of Indian civilization", True,
                     "From the Indus cities to the modern Republic in one connected sweep."),
                    ("continuity", "Why Indian civilization is called continuous", True,
                     "What continuity does and does not mean, with the evidence usually cited."),
                ],
            },
            {
                "id": "m1-features",
                "title": "Features of Indian Culture",
                "summary": "The recurring traits that give Indian culture its character, and honest critical perspectives on them.",
                "subtopics": [
                    ("unity-diversity", "Unity in diversity", False,
                     "How many languages, faiths and regions sit inside one shared civilization."),
                    ("spirituality-dharma", "Spirituality and the idea of Dharma", False,
                     "The spiritual outlook, dharma as duty and order, and the four goals of life."),
                    ("pluralism", "Tolerance, pluralism and synthesis", False,
                     "Openness to many paths, and the long history of cultural blending."),
                    ("continuity-adaptability", "Continuity and adaptability", False,
                     "Holding on to core ideas while absorbing change."),
                    ("social-institutions", "Social institutions: family, ashramas and samskaras", True,
                     "The family, the four stages of life, life-cycle rites and the varna-jati debate."),
                    ("arts-languages", "Languages, literature, arts and architecture", True,
                     "Classical languages, dance and music, and the major architectural styles."),
                    ("festivals", "Festivals, customs and the cultural calendar", True,
                     "Why festivals are repeated lessons in values, seasons and community."),
                    ("values", "Core values: Vasudhaiva Kutumbakam, Ahimsa, Seva", True,
                     "The value vocabulary that shows up across texts, laws and daily life."),
                    ("critical", "Critical perspectives and contemporary challenges", True,
                     "Inequality, gender, change and the danger of romanticising any culture."),
                ],
            },
        ],
    },
]

# Modules named in the syllabus PDF but not built yet (titles and hours only).
UPCOMING = [
    {"n": 6, "title": "Contemporary relevance", "hours": 1},
]

# Module 2 lives in its own file to keep this one readable.
from syllabus_spec_m2 import MODULE2  # noqa: E402
MODULES.append(MODULE2)
from syllabus_spec_m3 import MODULE3  # noqa: E402
MODULES.append(MODULE3)
from syllabus_spec_m4 import MODULE4  # noqa: E402
MODULES.append(MODULE4)
from syllabus_spec_m5 import MODULE5  # noqa: E402
MODULES.append(MODULE5)
