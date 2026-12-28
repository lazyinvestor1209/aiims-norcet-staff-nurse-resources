"""Seven additional reviewed pictorial nursing lessons. Original drawings only.
All diagrams are simplified illustrations; neither clinical images nor exam copies.
Sources were inspected 28 Dec 2026.
"""
import math
import approved_template as theme

VISUAL_ADDITIONS=(
 {"id":"visual-hearing-path-v1","topic":"How the ear hears","subject":"Eye and ENT Nursing","source_name":"NIH NIDCD","source":"https://www.nidcd.nih.gov/health/how-do-we-hear","diagram":"ear",
  "cards":(
  ("Follow the sound pathway","all","Sound reaches the eardrum, passes through middle-ear bones and activates structures in the cochlea.","Outer, middle, then inner ear."),
  ("Sound reaches the eardrum","drum","Sound waves move along the ear canal and cause the eardrum to vibrate.","The eardrum vibrates."),
  ("Middle-ear bones transmit vibration","bones","Three small bones amplify and transfer vibration toward the cochlea.","Ossicles transfer vibrations."),
  ("Cochlea changes vibration to signals","cochlea","Fluid movement inside the cochlea bends sensory hair cells, helping create electrical signals.","Cochlea contains sensory hair cells."),
  ("The nerve carries the message","nerve","The auditory nerve carries electrical signals to the brain, where they are interpreted as sound.","Auditory nerve to brain."))},
 {"id":"visual-eye-light-path-v1","topic":"How the eye focuses light","subject":"Eye and ENT Nursing","source_name":"NIH National Eye Institute","source":"https://www.nei.nih.gov/eye-health-information/healthy-vision/how-eyes-work","diagram":"eye",
  "cards":(
  ("Follow light through the eye","all","Light passes through the cornea and pupil. The lens focuses it on the retina, which sends signals onward.","Light first; nerve signals later."),
  ("Cornea bends incoming light","cornea","The transparent cornea at the front of the eye bends incoming light.","Cornea helps focus light."),
  ("Iris controls the pupil","iris","The iris changes the size of the pupil, controlling how much light enters.","Iris changes pupil size."),
  ("Lens focuses the image","lens","The lens works with the cornea to bring light into focus on the retina.","Lens helps focus on retina."),
  ("Retina converts light to signals","retina","Photoreceptors in the retina convert light into electrical signals carried to the brain through the optic nerve.","Retina senses; optic nerve carries."))},
 {"id":"visual-female-reproductive-tract-v1","topic":"Internal female reproductive organs","subject":"Gynecological Nursing","source_name":"NIH NCI SEER","source":"https://training.seer.cancer.gov/ovarian/anatomy/","extra_source":"https://training.seer.cancer.gov/anatomy/reproductive/female/tract.html","diagram":"reproductive",
  "cards":(
  ("Recognize the internal organs","all","The uterus lies between paired ovaries and uterine tubes. Its narrow lower part leads to the cervix and vagina.","Identify each organ by position."),
  ("Ovaries produce and release ova","ovaries","Ovaries contain developing egg cells and release reproductive hormones.","Ovaries produce ova and hormones."),
  ("Uterine tubes carry ova","tubes","The uterine tubes help move ova toward the uterus. Their fringed ends lie near the ovaries.","Tubes lie near, not attached to, ovaries."),
  ("Uterus and inner lining","uterus","The muscular uterus has an inner lining called the endometrium. It accommodates a developing pregnancy.","Endometrium lines the uterus."),
  ("Cervix connects to the vagina","cervix","The cervix is the narrow lower part of the uterus and opens toward the vagina.","Cervix is the lower uterine region."))},
 {"id":"visual-cell-structure-v1","topic":"A typical human cell","subject":"Anatomy and Physiology","source_name":"NIH NCI SEER","source":"https://training.seer.cancer.gov/anatomy/cells_tissues_membranes/cells/structure.html","diagram":"cell",
  "cards":(
  ("Recognize a typical cell","all","A typical nucleated human cell has a boundary membrane, cytoplasm and internal structures including a nucleus.","This is a generalized cell."),
  ("Membrane controls exchange","membrane","The cell membrane separates inside from outside and controls the movement of substances across it.","Membrane is the boundary."),
  ("Nucleus contains genetic material","nucleus","In a typical nucleated cell, the nucleus contains DNA and helps regulate cellular activities.","The nucleus contains DNA."),
  ("Cytoplasm surrounds structures","cytoplasm","Cytoplasm is the region inside the cell outside the nucleus. It includes fluid and suspended organelles.","Organelles lie in cytoplasm."),
  ("Organelles perform different jobs","organelles","Structures such as mitochondria, ribosomes and the Golgi apparatus have specialized roles in the cell.","Organelles have distinct roles."))},
 {"id":"visual-muscle-tissue-types-v1","topic":"Three types of muscle tissue","subject":"Musculoskeletal System","source_name":"NIH NCI SEER","source":"https://training.seer.cancer.gov/anatomy/cells_tissues_membranes/tissues/muscle.html","diagram":"muscle",
  "cards":(
  ("Compare three muscle types","all","Skeletal, smooth and cardiac muscle all contract, but their structures and control differ.","Three types; one ability to contract."),
  ("Skeletal muscle has stripes","skeletal","Skeletal muscle fibres are long, striped and generally under voluntary control.","Skeletal: striped and voluntary."),
  ("Smooth muscle is not striped","smooth","Smooth muscle cells are spindle-shaped and lack visible striations. They act without voluntary control.","Smooth: spindle-shaped, involuntary."),
  ("Cardiac muscle branches","cardiac","Cardiac muscle has branching, striped fibres joined by specialized contacts. It contracts involuntarily.","Cardiac: branched and striped."),
  ("Use shape as a recall clue","all","Compare stripes, branching and spindle shape to distinguish the three simplified tissue patterns.","Shape helps recall muscle type."))},
 {"id":"visual-tooth-structure-v1","topic":"Basic tooth structure","subject":"Nursing Foundations","source_name":"NIH NIDCR","source":"https://www.nidcr.nih.gov/sites/default/files/2021-04/Open-Wide-and-Trek-Inside.pdf#page=55","diagram":"tooth",
  "cards":(
  ("Recognize a tooth cross-section","all","The crown lies above the gum and the root extends into its socket. The internal tissues have distinct jobs.","Crown above, root below."),
  ("Enamel covers the crown","enamel","Enamel is the hard outer tissue protecting the crown of the tooth.","Enamel covers the crown."),
  ("Dentin lies beneath enamel","dentin","Dentin forms much of the tooth. In the crown it lies under the enamel and around the pulp.","Dentin surrounds the pulp."),
  ("Pulp contains nerves and vessels","pulp","Pulp is the soft internal tissue containing blood vessels and nerves.","Pulp is living soft tissue."),
  ("Root is covered by cementum","root","The root is covered by a thin layer called cementum, which helps anchor it through supporting fibres.","Cementum covers the root."))},
 {"id":"visual-placenta-cord-v1","topic":"Placenta and umbilical blood flow","subject":"Obstetric Nursing","source_name":"NHS West Suffolk / NHS pregnancy guide","source":"https://www.wsh.nhs.uk/CMS-Documents/Patient-leaflets/Maternity/6929-1-Single-Umbilical-Artery-v2.pdf#page=1","extra_source":"https://www.nhs.uk/best-start-in-life/pregnancy/week-by-week-guide-to-pregnancy/2nd-trimester/week-14/","diagram":"placenta",
  "cards":(
  ("The placenta supports the fetus","all","The placenta attaches to the uterus and connects to the fetus through the umbilical cord.","Placenta links to fetus by cord."),
  ("The placenta helps exchange","placenta","Oxygen and nutrients pass toward the fetus and waste products pass in the other direction through placental exchange.","Exchange occurs at the placenta."),
  ("One vein usually carries blood in","vein","The umbilical vein carries oxygen-rich blood and nutrients from the placenta toward the fetus.","Umbilical vein: toward fetus."),
  ("Two arteries usually carry blood out","arteries","The two umbilical arteries return blood from the fetus toward the placenta.","Umbilical arteries: toward placenta."),
  ("Remember the usual cord pattern","all","A typical umbilical cord has one vein and two arteries. Variations need appropriate clinical assessment.","Usual cord: two arteries, one vein."))},
)

def _legend(d,labels,focus,x=650,y=496,step=54):
    for i,(name,label,color) in enumerate(labels):
        top=y+i*step
        d.rounded_rectangle((x,top,x+42,top+34),radius=7,fill=color,outline=theme.NAVY,width=4 if name==focus else 1)
        theme.tx(d,(x+56,top+17),label,26,theme.NAVY,focus in (name,"all"),"lm")

def _arrow(d,start,end,col,width=7):
    d.line((*start,*end),fill=col,width=width)
    dx=end[0]-start[0];dy=end[1]-start[1];ang=math.atan2(dy,dx)
    points=[end]+[(end[0]-19*math.cos(ang+a),end[1]-19*math.sin(ang+a)) for a in (-.65,.65)]
    d.polygon(points,fill=col)

def draw_extra(d,kind,focus):
    """Draw original geometry into the supplied visual panel, no external assets."""
    blue="#69A9D4"; pink="#E69B9D"; red="#B94D59"; gold="#F1CD78"; purple="#7564AA"; dark=theme.NAVY
    thick=lambda k: 7 if focus==k else 3
    if kind=="ear":
        # Side pathway diagram; explicitly not a full anatomical ear cross-section.
        d.arc((125,503,265,697),80,300,fill=pink,width=25)
        d.line((218,590,316,590),fill=gold,width=38)
        d.line((316,551,329,629),fill=red,width=thick("drum")+5)
        d.line((335,585,370,557,399,588,425,569),fill=purple,width=thick("bones")+4)
        for x,y in ((335,585),(370,557),(399,588),(425,569)):
            d.ellipse((x-8,y-8,x+8,y+8),fill=purple)
        points=[]
        for i in range(100):
            a=i*.15;r=56-i*.50
            points.append((490+math.cos(a)*r,595+math.sin(a)*r))
        d.line(points,fill=blue,width=thick("cochlea")+5,joint="curve")
        d.line((536,598,605,576),fill=gold,width=thick("nerve")+4)
        _legend(d,(("drum","Eardrum",red),("bones","Middle-ear bones",purple),("cochlea","Cochlea",blue),("nerve","Auditory nerve",gold)),focus)
        theme.tx(d,(184,707),"Outer ear",24,dark,True,"mm")
        theme.tx(d,(282,657),"Canal",23,dark,True,"mm")
    elif kind=="eye":
        d.ellipse((180,494,594,720),fill="#E6F1F7",outline=dark,width=2)
        d.arc((124,521,238,693),90,270,fill=blue,width=thick("cornea")+7)
        d.line((202,516,202,566),fill=purple,width=thick("iris")+5)
        d.line((202,646,202,697),fill=purple,width=thick("iris")+5)
        d.ellipse((246,545,304,670),fill=gold,outline="#B38A2B",width=thick("lens"))
        d.arc((198,502,584,712),-80,80,fill=red,width=thick("retina")+6)
        d.line((583,607,626,607),fill=red,width=10)
        # Optical path schematic, not a prescription for a refractive correction.
        for y in (580,607,635):
            d.line((133,y,252,y,566,607),fill="#B78C3E",width=3)
        _legend(d,(("cornea","Cornea",blue),("iris","Iris",purple),("lens","Lens",gold),("retina","Retina / optic nerve",red)),focus)
        theme.tx(d,(209,708),"Pupil opening",22,dark,True,"mm")
    elif kind=="reproductive":
        # Uterine tubes end close to the ovaries, not directly attached.
        d.polygon([(319,529),(431,529),(446,569),(415,639),(394,659),(355,659),(335,639),(305,569)],fill=pink,outline=dark,width=thick("uterus"))
        d.polygon([(342,554),(410,554),(398,604),(380,630),(354,604)],fill="#F8D5D2",outline=red,width=3)
        d.line((318,537,271,515,228,528,208,559),fill=purple,width=thick("tubes")+7,joint="curve")
        d.line((430,537,479,515,522,528,541,559),fill=purple,width=thick("tubes")+7,joint="curve")
        for x in (169,580):
            d.ellipse((x-30,563,x+30,606),fill=gold,outline=dark,width=thick("ovaries"))
        d.rounded_rectangle((354,653,394,683),radius=9,fill=red,outline=dark,width=thick("cervix"))
        d.rounded_rectangle((346,685,402,727),radius=8,fill="#EEC0BF",outline=dark,width=2)
        _legend(d,(("ovaries","Ovaries",gold),("tubes","Uterine tubes",purple),("uterus","Uterus",pink),("cervix","Cervix",red)),focus)
        theme.tx(d,(464,709),"Vagina",24,dark,True,"lm")
        d.line((403,706,455,706),fill=dark,width=2)
    elif kind=="cell":
        d.ellipse((127,495,610,726),fill="#D9EEF7",outline=blue,width=thick("membrane")+3)
        d.ellipse((310,548,428,662),fill=purple,outline=dark,width=thick("nucleus"))
        d.ellipse((350,580,386,616),fill="#AFA0D8")
        # Generic organelles, not to scale or intended to identify every subtype.
        for x,y in ((225,558),(500,555),(206,655),(509,656)):
            d.ellipse((x-35,y-16,x+35,y+16),fill=gold,outline=dark,width=thick("organelles"))
            d.line((x-24,y,x-12,y-7,x+5,y+7,x+23,y-3),fill="#9F793C",width=3)
        for x,y in ((275,590),(467,613),(288,685),(462,689)):
            d.ellipse((x,y,x+9,y+9),fill="#507F9F")
        if focus=="cytoplasm": d.ellipse((541,595,582,633),outline=dark,width=4)
        _legend(d,(("membrane","Cell membrane",blue),("nucleus","Nucleus",purple),("cytoplasm","Cytoplasm","#D9EEF7"),("organelles","Organelles",gold)),focus)
    elif kind=="muscle":
        d.rounded_rectangle((136,504,606,565),radius=20,fill=pink,outline=dark,width=thick("skeletal"))
        for x in range(162,588,23): d.line((x,507,x,561),fill=red,width=5)
        for x in (195,355,515): d.ellipse((x,512,x+19,522),fill=purple)
        d.polygon([(142,617),(250,590),(365,581),(492,590),(606,617),(492,644),(365,653),(250,644)],fill=gold,outline=dark,width=thick("smooth"))
        d.ellipse((347,608,382,626),fill=purple)
        d.line((146,699,310,699,460,665,604,665),fill=pink,width=33,joint="curve")
        d.line((310,699,469,729,604,729),fill=pink,width=30,joint="curve")
        for x,y in ((177,699),(223,699),(275,699),(370,685),(418,674),(489,665),(545,665),(490,729),(545,729)):
            d.line((x,y-14,x,y+14),fill=red,width=4)
        if focus=="cardiac": d.rounded_rectangle((130,654,616,744),radius=17,outline=dark,width=3)
        _legend(d,(("skeletal","Skeletal",pink),("smooth","Smooth",gold),("cardiac","Cardiac",red)),focus,y=516,step=84)
    elif kind=="tooth":
        # Root and crown cross-section: enamel only over crown, cementum on root.
        d.polygon([(193,588),(214,671),(238,728),(260,690),(290,657),(316,690),(340,728),(364,671),(389,588)],fill="#D7B67B",outline=dark,width=thick("root"))
        d.polygon([(193,588),(169,551),(186,507),(235,493),(290,510),(345,493),(394,507),(411,551),(389,588)],fill="#F9F8ED",outline=blue,width=thick("enamel"))
        d.polygon([(209,580),(192,550),(210,524),(244,514),(290,530),(336,514),(370,524),(388,550),(373,580),(357,648),(340,701),(318,655),(290,626),(262,655),(240,701),(223,648)],fill=gold,outline="#A98349",width=thick("dentin"))
        d.polygon([(267,559),(311,559),(316,590),(301,629),(338,691),(328,705),(290,655),(252,705),(242,691),(279,629),(264,590)],fill=red,outline=dark,width=thick("pulp"))
        d.line((124,589,183,589),fill=pink,width=10);d.line((399,589,446,589),fill=pink,width=10)
        theme.tx(d,(473,589),"Gum line",25,dark,True,"lm")
        _legend(d,(("enamel","Enamel","#F9F8ED"),("dentin","Dentin",gold),("pulp","Pulp",red),("root","Root covering","#D7B67B")),focus)
    elif kind=="placenta":
        # Exchange illustration, with separate maternal/fetal blood paths.
        d.rounded_rectangle((122,518,273,690),radius=20,fill="#F5D0C9",outline=dark,width=2)
        theme.tx(d,(198,604),"Maternal",24,dark,True,"mm")
        d.ellipse((302,503,434,705),fill=pink,outline=dark,width=thick("placenta"))
        theme.tx(d,(366,604),"Placenta",22,dark,True,"mm")
        d.rounded_rectangle((515,518,616,690),radius=20,fill="#D7EBF7",outline=dark,width=2)
        theme.tx(d,(566,603),"Fetus",24,dark,True,"mm")
        _arrow(d,(267,573),(306,573),red,6);_arrow(d,(306,644),(267,644),blue,6)
        _arrow(d,(432,554),(519,554),red,thick("vein")+4)
        _arrow(d,(519,610),(432,610),blue,thick("arteries")+2)
        _arrow(d,(519,660),(432,660),blue,thick("arteries")+2)
        _legend(d,(("placenta","Placental exchange",pink),("vein","One vein",red),("arteries","Two arteries",blue)),focus,y=521,step=74)
    else:
        raise ValueError("Unreviewed extra visual diagram.")
