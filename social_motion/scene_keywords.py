"""Scene-specific original visual vocabulary and render review (no model call).

Keyword choice is a planning aid; actual renderer capabilities and frame QA
determine whether a requested effect was performed. Avoid keyword stuffing.
"""
from dataclasses import dataclass

# Values from previously documented visible creator labels and original author
# recommendations, not unknown private prompts or copied scene instructions.
BANK={
 "india_geography":("rights-cleared physical India context","source-aligned river trace","precise region zoom","native DEM terrain",
                    "vertical exaggeration labelled","measured regional section","uncluttered cartographic labels","neutral shaded relief"),
 "clinical":("source-verified anatomy","clinical neutral lighting","sectional cutaway","anatomical landmark focus",
             "source-correct flow path","clinically accurate mechanism","sharp label-safe view","realistic tissue material"),
 "exam":("short readable exam stem","precise diagram","stepwise reveal","answer emphasis","clear timer",
         "source fact highlight","neutral comparison","minimal visual labels"),
 "science":("original mechanism geometry","light ray direction","measured scale","progressive cutaway",
            "selective object isolation","cause-effect reveal","neutral materials","source-correct comparison"),
 "history":("evidence-based reconstruction","era-correct props","historical reconstruction label","chronological timeline",
            "source-verified map","document evidence highlight","motivated perspective change","readable date labels"),
 "landscape_fictional":("terrain displacement","instancing","procedural variation","subsurface scattering","wind animation",
                       "golden hour lighting","volumetric fog","god rays","depth of field","color grading"),
 "fictional_story":("original fictional setting","foreground-middle-background depth","motivated camera push",
                    "PBR surface response","procedural noise detail","subtle contact shadows","low-volume fog",
                    "restrained particle motion","cosmetic secondary motion","purposeful practical light"),
 "software":("original architecture graph","data-flow trace","readable code highlight","edge-case step reveal",
             "source-checked API behavior","clear component hierarchy","minimal technical labels","before-after comparison"),
 "space":("source-verified planetary scale","labelled illustrative scale","orbital plane context","source-correct light geometry",
          "meaningful relative motion","native 3D planetary surface","neutral science labels","planetary comparison"),
}
# Known 2D editorial adapter, graphic types only; no 3D/PBR/physics claim.
EDITORIAL={
 "title":("focused opening headline","clean type hierarchy","uncluttered contrast"),
 "list":("ordered item reveal","clean type hierarchy","uncluttered contrast"),
 "timeline":("chronological node reveal","short stage labels","clean type hierarchy"),
 "number":("exact numeric emphasis","minimal supporting label","uncluttered contrast"),
 "reveal":("cause-effect reveal","focused answer emphasis","clean type hierarchy"),
 "document":("source fact highlight","short evidence labels","uncluttered contrast"),
 "map":("source-aligned local linework","reviewed region highlight","uncluttered cartographic labels"),
}
def select_keywords(topic,kind,terms,*,route):
    if topic not in BANK or kind not in EDITORIAL or route not in ("editorial_2d","native_3d_review"):
        raise ValueError("SCENE_KEYWORD_SCOPE")
    allowed=EDITORIAL[kind] if route=="editorial_2d" else BANK[topic]
    if type(terms) is not tuple or not 2<=len(terms)<=5 or len(set(terms))!=len(terms) or any(t not in allowed for t in terms):
        raise ValueError("SCENE_KEYWORD_MISMATCH")
    return tuple(terms)

def author_scene_prompt(topic,kind,terms,*,route):
    """Actual review-only authoring request; no model/API execution."""
    chosen=select_keywords(topic,kind,terms,route=route)
    return ("Original source-reviewed scene for "+topic+" / "+kind+". Use only relevant terms: "+", ".join(chosen)
            +". Apply terms only if the actual scene and renderer support them. Keep exact factual geometry, rights and source; "
            "no unrelated keyword stacking, no copied creator scene. No on-canvas renderer/3D/AI/debug/footer/preview badges, "
            "only scene, relevant educational labels and actual timed spoken captions, tiny relevant signature if useful. No oversized top/bottom bars. Preserve safe areas and natural full-screen scene; sparse original meaningful sound cues and optional low environmental ambience only when useful, clear narrator. Keep required AI disclosure and attribution in "
            "caption/platform metadata; do not omit mandatory visible attribution if licence requires it. Actual media/source/audio "
            "review must pass before any publication. This is a draft, not authorization.")
