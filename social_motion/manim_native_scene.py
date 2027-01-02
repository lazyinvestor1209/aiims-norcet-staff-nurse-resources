"""Trusted, allowlisted Manim CE scene module; never accepts code or arbitrary text."""
from pathlib import Path
import os
import sys

# Trusted sibling directory, not a path provided by the manifest.
sys.path.insert(0,str(Path(__file__).resolve().parent))
from manim_adapter import validate,answer
from manim import (Scene,Text,Rectangle,RoundedRectangle,Line,Arrow,Dot,VGroup,
                   FadeIn,Create,MoveAlongPath,Indicate,config,UP,DOWN,LEFT,RIGHT,
                   WHITE,BLUE_E,GREEN_C,ORANGE,TEAL_C,BLACK,linear)

config.frame_width=9
config.frame_height=16
config.background_color="#0B1322"

def txt(value,size=38,color=WHITE):
    return Text(value,font="DejaVu Sans",font_size=size,color=color)

def step_card(value,y):
    t=txt(value,43).move_to([0,y,0])
    if t.width>7.7:t.scale_to_fit_width(7.7)
    return t

class HeldNativeScene(Scene):
    def construct(self):
        path=Path(os.environ["JUSTMOCK_MANIM_PLAN"]).resolve(strict=True)
        if path.name!="scene.json" or path.parent!=Path.cwd().resolve():
            raise ValueError("manifest must be in trusted isolated render directory")
        plan=validate(path.read_bytes(),expected_source_receipt_sha256=os.environ["JUSTMOCK_MANIM_SOURCE_SHA"],
                      expected_manifest_sha256=os.environ["JUSTMOCK_MANIM_MANIFEST_SHA"],
                      allow_smoke=os.environ.get("JUSTMOCK_MANIM_SMOKE")=="1")
        s=plan.dimensions[3]/3
        if plan.template=="ratio_percent":self.ratio(plan,s)
        elif plan.template=="speed_distance_time":self.speed(plan,s)
        elif plan.template=="client_api_db":self.data_flow(plan,s)
        else:raise ValueError("unknown trusted template")

    def ratio(self,p,s):
        a,b=p.param("a"),p.param("b");total=a+b
        title=step_card(f"A : B = {a} : {b}",4.3)
        width=min(2.6,(6.8-.06*(total-1))/total)
        parts=VGroup(*[RoundedRectangle(width=width,height=1.15,corner_radius=.06,
                           stroke_width=1.3,stroke_color=WHITE,
                           fill_color=TEAL_C if j<a else ORANGE,fill_opacity=.92) for j in range(total)])
        parts.arrange(RIGHT,buff=.06).move_to([0,1.6,0])
        lab_a=txt(f"A = {a}",30,TEAL_C).next_to(parts[:a],DOWN,buff=.22)
        lab_b=txt(f"B = {b}",30,ORANGE).next_to(parts[a:],DOWN,buff=.22)
        self.play(FadeIn(title),FadeIn(parts),FadeIn(lab_a),FadeIn(lab_b),run_time=s/2);self.wait(s/2)
        total_t=step_card(f"Total parts = {total}",-.65)
        self.play(FadeIn(total_t),Indicate(parts[:a],color=TEAL_C),run_time=s/2);self.wait(s/2)
        result=step_card(f"A share = {a}/{total} = {answer(p)}",-2.7)
        self.play(FadeIn(result),run_time=s/2);self.wait(s/2)

    def speed(self,p,s):
        m,seconds=p.param("metres"),p.param("seconds")
        title=step_card("Illustrative constant speed",4.2)
        line=Line([-3.2,1,0],[3.2,1,0],color=WHITE,stroke_width=4)
        start=Dot(line.get_start(),color=TEAL_C,radius=.2)
        alt=txt(f"{m} m in {seconds} s",31).next_to(line,UP,buff=.65)
        self.play(FadeIn(title),Create(line),FadeIn(start),FadeIn(alt),run_time=s/2);self.wait(s/2)
        self.play(MoveAlongPath(start,line,rate_func=linear),run_time=s/2);self.wait(s/2)
        result=step_card(f"{m} ÷ {seconds} = {answer(p)}",-1.8)
        self.play(FadeIn(result),run_time=s/2);self.wait(s/2)

    def data_flow(self,p,s):
        title=step_card("Example request flow",5.2)
        boxes=VGroup()
        for label,y,col in [("Client",3.0,TEAL_C),("API",0,BLUE_E),("Database",-3.0,GREEN_C)]:
            r=RoundedRectangle(width=5.9,height=1.5,corner_radius=.22,stroke_width=2,
                               stroke_color=col,fill_color=col,fill_opacity=.22).move_to([0,y,0])
            boxes.add(VGroup(r,txt(label,35).move_to(r)))
        a=Arrow(boxes[0].get_bottom(),boxes[1].get_top(),buff=.12,color=WHITE)
        b=Arrow(boxes[1].get_bottom(),boxes[2].get_top(),buff=.12,color=WHITE)
        token=Dot(a.get_start(),color=ORANGE,radius=.18)
        self.play(FadeIn(title),FadeIn(boxes),Create(a),Create(b),run_time=s/2);self.wait(s/2)
        self.add(token);self.play(MoveAlongPath(token,a,rate_func=linear),run_time=s/2);self.wait(s/2)
        token.move_to(b.get_start());self.play(MoveAlongPath(token,b,rate_func=linear),run_time=s/2)
        self.wait(s/2)
