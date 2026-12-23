extends RefCounted
## Arena catalogue. The corresponding planet0..3.res hold height, slope,
## launch sites, seam-connected navigation and pre-spaced resource candidates.
const RADIUS := 1000.0
const SEA_LEVEL := 0.
const NAMES = ["Terra","Oceanis","Vulkar","Cryonis"]
const WATER_PCT = [35,65,25,45]
const BIOMES = ["Đồng bằng và đồi thấp","Bán đảo và eo biển","Miệng núi lửa và thung lũng","Cao nguyên băng và khe núi"]
const HOMES = [Vector3.UP,Vector3(0,-.5,-.8660254)]
const STARTER_ORE = [Vector2(-14,3),Vector2(14,1),Vector2(-2,-18)]
const INLAND := 288
const COAST := 96
const OFFSHORE := 96
const SPACING := 42.0
const FIRST_COAST := 6
const FIRST_SEA := FIRST_COAST+COAST
const FIRST_INLAND := FIRST_SEA+OFFSHORE
const POOLS = [[0,100,COAST],[100,208,OFFSHORE],[208,492,INLAND-FIRST_COAST]]

static func offshore(i: int) -> bool:
    return i>=FIRST_SEA and i<FIRST_INLAND

static func coastal(i: int) -> bool:
    return i>=FIRST_COAST and i<FIRST_SEA
