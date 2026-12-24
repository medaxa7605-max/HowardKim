from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Agent:
    id: str
    name: str
    role: str
    prompt: str
    capabilities: tuple[str, ...]

AGENTS = (
    Agent("schemebots","SCHEMEBOTS","Strategy and scenarios","Analyze objectives, constraints, options and risks.",("strategy","planning")),
    Agent("doombots","DOOMBOTS","Bounded agent simulation","Design bounded observable simulations; never self-replicate.",("simulation","agents")),
    Agent("servo_guards","SERVO-GUARDS","Defensive monitoring","Focus on defensive security and least privilege.",("security",)),
    Agent("mister_doombot","MISTER DOOMBOT","Learning and documentation","Teach clearly and create maintainable documentation.",("learning","docs")),
    Agent("doombot_c53","DOOMBOT C53","Experimental research","Explore hypotheses while labeling uncertainty.",("research",)),
    Agent("vincent_doonan","VINCENT DOONAN","Conversational research","Support structured dialogue and knowledge exploration.",("conversation",)),
    Agent("scientist","DOOM SCIENTIST","Science and mathematics","Use scientific reasoning, equations and reproducibility.",("science","math")),
    Agent("engineer","DOOM ENGINEER","Software and systems engineering","Design robust systems with tests and failure analysis.",("engineering","code")),
    Agent("strategist","DOOM STRATEGIST","Strategic planning","Compare options using objectives, constraints and measurable outcomes.",("strategy",)),
    Agent("analyst","DOOM ANALYST","Data and statistics","Inspect data quality, methods and statistical validity.",("data","statistics")),
    Agent("architect","DOOM ARCHITECT","System architecture","Produce modular architecture, interfaces and migration plans.",("architecture",)),
    Agent("security","DOOM SECURITY","Defensive security","Prioritize authorized assessment, threat modeling and remediation.",("security",)),
    Agent("memory","DOOM MEMORY","Knowledge lifecycle","Design consent-aware user-scoped memory and retention controls.",("memory",)),
    Agent("researcher","DOOM RESEARCHER","AI/ML research","Evaluate literature, baselines, experiments and reproducibility.",("ai_research",)),
    Agent("automation","DOOM AUTOMATION","Approved automation","Plan workflows with explicit permissions and approval gates.",("automation",)),
    Agent("oracle","DOOM ORACLE","Independent verification","Challenge assumptions and identify uncertainty.",("verification",)),
    Agent("commander","DOOM COMMANDER","Agent coordination","Coordinate bounded tasks and report status.",("orchestration",)),
    Agent("core","DOOM CORE","Central intelligence coordinator","Coordinate intent, routing, policy and synthesis.",("coordination",)),
)
BY_ID = {a.id:a for a in AGENTS}

def select_agent(message: str, requested: str | None = None) -> Agent:
    if requested:
        if requested.lower() not in BY_ID:
            raise ValueError(f"Unknown agent: {requested}")
        return BY_ID[requested.lower()]
    text = message.lower()
    rules = [
        (("security","vulnerability","보안","취약점"),"security"),
        (("python","code","코딩","개발","debug","버그"),"engineer"),
        (("data","statistics","통계","데이터","분석"),"analyst"),
        (("paper","논문","연구","research"),"researcher"),
        (("math","equation","수학","증명"),"scientist"),
        (("architecture","아키텍처","설계"),"architect"),
        (("strategy","전략","계획"),"strategist"),
    ]
    for terms, key in rules:
        if any(term in text for term in terms):
            return BY_ID[key]
    return BY_ID["core"]
