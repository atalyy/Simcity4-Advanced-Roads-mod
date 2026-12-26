"""Resource targets and NAM package dependencies for Grade Separation."""

PACKAGE = "SC4-Advanced-Roads-Grade-Separation-v0.2.dat"
GROUP = 0x1ABE787D
DECKS = "EU_Common_Draggable Road Viaducts.dat"
BASE_DECKS = "NetworkAddonMod_RoadViaducts_Draggable_Textures.dat"
VIADUCT_MODELS = "NetworkAddonMod_RoadViaducts_Draggable.dat"
FLEX = "NetworkAddonMod_RoadViaducts_FLEX_Overpasses.dat"
RHW_TEXTURES = "EU_Common_RHW-4.dat"
RHW_MODELS = "RealHighway_RHW-4.dat"
PORTALS = "NetworkAddonMod_FlexibleUnderpasses_SubwayDraggable.dat"
PORTAL_TEXTURES = "NetworkAddonMod_FlexibleUnderpasses_SubwayDraggable_Textures.dat"
DECK_MATERIALS = (0x5C00000E, 0x5C01000E, 0x5C02000E)
RHW_MATERIAL = 0x5713000E
PORTAL_MATERIALS = frozenset(range(0x53E70040, 0x53E70044)) | frozenset(range(0x53E71040, 0x53E71044))
SOURCE_PACKAGES = (DECKS, BASE_DECKS, VIADUCT_MODELS, FLEX, RHW_TEXTURES, RHW_MODELS, PORTALS, PORTAL_TEXTURES)
DECK_TEXTURE_IDS = frozenset(iid for maximum in DECK_MATERIALS for iid in range(maximum - 4, maximum + 1))
ALLOWED_DONORS = {
    DECKS: frozenset(DECK_MATERIALS),
    BASE_DECKS: DECK_TEXTURE_IDS,
    RHW_TEXTURES: frozenset(range(RHW_MATERIAL - 4, RHW_MATERIAL + 1)),
    "zEU_Common_Embedded-MipMaps.dat": frozenset({RHW_MATERIAL}),
    PORTAL_TEXTURES: PORTAL_MATERIALS,
}
TEXTURE_IDS = frozenset().union(*ALLOWED_DONORS.values())
TRAFFIC_SIMULATOR = (0x6534284A, 0xE7E2C2DB, 0xC9133286)
