from manim import *
config.pixel_width, config.pixel_height, config.frame_rate = 1080, 1920, 30
config.frame_width = 9; config.frame_height = 16
class Vencidos(Scene):
    def construct(self):
        self.camera.background_color = "#0B1626"
        t = Text("SALARIOS VENCIDOS", font="Inter", weight=BOLD, color="#F2B544").scale(0.9).to_edge(UP, buff=1.5)
        meses = VGroup(*[RoundedRectangle(corner_radius=0.15, width=1.6, height=1.2, color=WHITE, stroke_opacity=.3) for _ in range(12)]).arrange_in_grid(4, 3, buff=0.25)
        nums = VGroup(*[Text(str(i + 1), font="Inter", weight=BOLD).scale(0.6).move_to(m) for i, m in enumerate(meses)])
        self.play(Write(t)); self.play(LaggedStart(*[Create(m) for m in meses], lag_ratio=.05), run_time=1)
        self.play(LaggedStart(*[m.animate.set_fill("#F2B544", 1) for m in meses], lag_ratio=.12), FadeIn(nums), run_time=2.4)
        tope = Text("MÁXIMO 12 MESES", font="Inter", weight=BOLD, color="#E5645A").scale(0.6).next_to(meses, DOWN, buff=0.6)
        self.play(GrowFromCenter(tope)); self.wait(0.6)
