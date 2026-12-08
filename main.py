import os
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem

from mechanical_properties import TensileTest, demo, load_csv
from alloy_theory import calculate_alloy

Window.clearcolor = (0.07, 0.08, 0.10, 1)

class MechUI(TabbedPanel):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.do_default_tab = False
        self.background_color = (0.07, 0.08, 0.10, 1)

        # --- Tab 1: Tensile Test ---
        tab1 = TabbedPanelItem(text="Tensile Test")
        tab1.background_color = (0.20, 0.45, 0.75, 1)
        layout1 = BoxLayout(orientation="vertical", padding=16, spacing=10)

        layout1.add_widget(Label(text="[b]Tensile Test Analysis[/b]", markup=True, font_size="20sp", size_hint=(1, 0.08)))
        self.l0 = TextInput(text="50", hint_text="L0 (mm)", multiline=False, input_filter="float")
        self.a0 = TextInput(text="100", hint_text="A0 (mm^2)", multiline=False, input_filter="float")
        layout1.add_widget(self.l0)
        layout1.add_widget(self.a0)

        btn_csv = Button(text="Load CSV from storage", background_color=(0.20, 0.45, 0.75, 1))
        btn_csv.bind(on_press=self.open_file)
        layout1.add_widget(btn_csv)

        btn_demo = Button(text="Run demo data", background_color=(0.20, 0.45, 0.75, 1))
        btn_demo.bind(on_press=self.run_demo)
        layout1.add_widget(btn_demo)

        self.status1 = Label(text="ready", size_hint=(1, 0.05), font_size="12sp")
        layout1.add_widget(self.status1)

        scroll1 = ScrollView(size_hint=(1, 0.40))
        self.out1 = Label(text="", markup=True, size_hint_y=None, halign="left", valign="top")
        self.out1.bind(texture_size=lambda w, v: setattr(w, "height", v[1]))
        self.out1.bind(width=lambda w, v: setattr(w, "text_size", (v, None)))
        scroll1.add_widget(self.out1)
        layout1.add_widget(scroll1)
        tab1.add_widget(layout1)
        self.add_widget(tab1)

        # --- Tab 2: Alloy Theory ---
        tab2 = TabbedPanelItem(text="Alloy Theory")
        tab2.background_color = (0.20, 0.45, 0.75, 1)
        layout2 = BoxLayout(orientation="vertical", padding=16, spacing=10)

        layout2.add_widget(Label(text="[b]Multi-Element Alloy Theory[/b]", markup=True, font_size="20sp", size_hint=(1, 0.08)))
        layout2.add_widget(Label(text="Enter atomic % (e.g., Fe:50, Cr:25, Ni:25)", font_size="14sp"))
        
        self.alloy_input = TextInput(text="Co:20, Cr:20, Fe:20, Mn:20, Ni:20", multiline=False, size_hint=(1, 0.1))
        layout2.add_widget(self.alloy_input)

        btn_calc = Button(text="Calculate Theoretical Properties", background_color=(0.20, 0.75, 0.45, 1))
        btn_calc.bind(on_press=self.calc_alloy)
        layout2.add_widget(btn_calc)

        self.status2 = Label(text="ready", size_hint=(1, 0.05), font_size="12sp")
        layout2.add_widget(self.status2)

        scroll2 = ScrollView(size_hint=(1, 0.50))
        self.out2 = Label(text="", markup=True, size_hint_y=None, halign="left", valign="top")
        self.out2.bind(texture_size=lambda w, v: setattr(w, "height", v[1]))
        self.out2.bind(width=lambda w, v: setattr(w, "text_size", (v, None)))
        scroll2.add_widget(self.out2)
        layout2.add_widget(scroll2)
        tab2.add_widget(layout2)
        self.add_widget(tab2)

    def open_file(self, instance):
        try:
            from plyer import filechooser
            filechooser.open_file(on_selection=self._picked, filters=[("CSV", "*.csv"), ("All", "*.*")])
        except Exception as e:
            self.status1.text = f"filechooser unavailable: {e}"

    def _picked(self, selection):
        if not selection: return
        path = selection[0]
        try:
            f, d = load_csv(path)
            self._calc_tensile(f, d)
            self.status1.text = f"loaded: {os.path.basename(path)}"
        except Exception as e:
            self.status1.text = f"error: {e}"

    def run_demo(self, instance):
        f, d = demo()
        self._calc_tensile(f, d)
        self.status1.text = "demo data loaded"

    def _calc_tensile(self, f, d):
        try:
            L0 = float(self.l0.text)
            A0 = float(self.a0.text)
        except ValueError:
            self.status1.text = "invalid L0 / A0"
            return
        try:
            t = TensileTest(f, d, L0, A0)
            self.out1.text = t.report()
        except Exception as e:
            self.status1.text = f"calc error: {e}"

    def calc_alloy(self, instance):
        raw = self.alloy_input.text
        try:
            comp = {}
            for part in raw.split(","):
                el, val = part.split(":")
                comp[el.strip()] = float(val.strip())
            
            res = calculate_alloy(comp)
            report = (
                f"[b]Alloy Properties:[/b]\n\n"
                f"Modulus E : {res['E_GPa']} GPa\n"
                f"VEC       : {res['VEC']}\n"
                f"Size diff : {res['Delta_pct']} %\n"
                f"Phase     : {res['Phase']}\n"
                f"Yield (YS): {res['YS_MPa']} MPa\n"
            )
            self.out2.text = report
            self.status2.text = "calculated"
        except Exception as e:
            self.status2.text = f"error: {e}"

class MechApp(App):
    def build(self):
        self.title = "MechProps Pro"
        return MechUI()

if __name__ == "__main__":
    MechApp().run()
