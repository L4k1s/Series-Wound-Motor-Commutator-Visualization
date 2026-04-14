# ==========================================
# Manim Visualization off the internal
# Signals of a series-wound-motor used in 
# electic train.
#
# The Simulations show the problem of the
# loop-currents precent when using the motor
# with AC-voltages
#
# Original Creator: L4k1s
# ==========================================

from manim import *

# ==========================================
# PARMETRIZATION
# ==========================================
params = {
    # --- Geometric Parameters ---
    'commu_width'       : 1,             # Width of the commutator segments
    'brush_width'       : 0.75,          # Width of the coal bush
    'num_commu'         : 8,             # number of commutator segments
    'height'            : 0.5,           # height of the commutator and brush
    'coil_length'       : 4,             # length of the coil segments
    'groove_offset'     : 0.05,          # offset of the windings from the groove center
    'wind_height'       : 0.5,           # height of the windings

    # --- Simulation Parameters ---
    'speed'             : 1,             # Speed of the commutator
    'phase'             : PI/4,          # Phase of the current at t=0
    'simulation_offset' : LEFT*3+UP*0.4, # offset of the simulation from ORIGIN
    'simuate_dc'        : False,         # True->DC, False->AC

    # --- Graph Paremeters ---
    'T_show'            : 1.5,           # number of periods to plot
    'steps_per_T'       : 100,           # timesteps per time period
    'scale_U'           : 1.5,           # scale factor for U-graph
    'scale_I_A'         : 1.0,           # scale factor for I_A-graph
    'scale_I_loop'      : 0.25,          # scale factor for I_loop-graph

    # --- Debug Paraters ---
    'simulation_debug'  : False,         # only simulate one period, faster rendering for debugging
}

# calculated Parameters
params['freq']         = params['speed']/params['commu_width']
params['T']            = 1/params['freq']
params['num_segments'] = 3*params['num_commu']
params['start']        = (params['commu_width']-params['brush_width'])/(2*params['speed'])
params['start_times']  = [params['start']+i*params['T'] for i in range(int(-params['T_show']), params['num_commu'])]
params['end']          = (params['brush_width'] + (params['commu_width']-params['brush_width'])/2)/params['speed']
params['end_times']    = [params['end']+i*params['T'] for i in range(int(-params['T_show']), params['num_commu'])]
params['t_sim']        = params['T']*(1 + (params['num_commu']-1) * (not params['simulation_debug']))

# ==========================================
# UTILITY FUNCTIONS
# ==========================================
def get_current(t):
    # change current waveform here if needed
    if params['simuate_dc']:
        # --- DC ---
        return 1
    else:
        # --- AC ---
        current = np.sin((2 * PI * t + params['phase']) * params['freq'])
        return current

def get_derivative(f, x, h=1e-3):
    return (f(x + h) - f(x - h)) / (2*h)

# ==========================================
# MANIM CLASS
# ==========================================
class SeriesWoundMotor(Scene):
    def construct(self):
        # add Value Tracker for tracking current time
        t = ValueTracker(0)
        t.add_updater(lambda m, dt: m.increment_value(dt))
        self.add(t)

        # add simulation manim Objects
        simulation = create_simulation(t)
        self.add(simulation)

        # mask simulation for clean view
        mask_right = Rectangle(width=10, height=10, fill_opacity=1, fill_color=BLACK, color=BLACK)
        mask_right.move_to(RIGHT*6) 
        self.add(mask_right)

        # add graph manim Objects
        graphs = create_graphs(t)
        self.add(graphs)

        # wait for simlaution to finish
        self.wait(params['t_sim'])

# ==========================================
# VISUALIZATION FUNCTIONS
# ==========================================
def create_simulation(t: ValueTracker) -> VGroup:
    # --- COMUTATOR WITH COILS ---
    comutator_segments = VGroup()

    for i in range(params['num_segments']):
        segment = VGroup()
        rect = Rectangle(
            width=params['commu_width'],
            height=params['height'],
            fill_opacity=1,
            fill_color=GREY,
            stroke_color=BLACK
        ).move_to(ORIGIN)
        idx = Tex(f"{i%8+1}").move_to(rect.get_center())
        segment.add(rect)
        segment.add(idx)
        segment.rect = rect
        coil_connect = Line(start=rect.get_top(), end=rect.get_top()+UP*0.75, stroke_color=RED)
        segment.add(coil_connect)

        coil = VGroup()
        coil_bottom_right = Line(start=coil_connect.get_end(), end=coil_connect.get_end()+RIGHT*(params['commu_width']*1.5-params['groove_offset'])+UP*params['wind_height'])
        coil_groove_right = Line(start=coil_bottom_right.get_end(), end=coil_bottom_right.get_end()+UP*(params['coil_length']-2*params['wind_height']))
        coil_top_right    = Line(start=coil_groove_right.get_end(), end=coil_groove_right.get_end()+LEFT*(2-params['groove_offset'])*params['commu_width']+UP*params['wind_height'])
        coil_top_left     = Line(start=coil_top_right.get_end(), end=coil_top_right.get_end()+LEFT*(2-params['groove_offset'])*params['commu_width']+DOWN*params['wind_height'])
        coil_groove_left  = Line(start=coil_top_left.get_end(), end=coil_top_left.get_end()+DOWN*(params['coil_length']-2*params['wind_height']))
        coil_bottom_left  = Line(start=coil_groove_left.get_end(), end=coil_groove_left.get_end()+RIGHT*(params['commu_width']*1.5-params['groove_offset'])+DOWN*params['wind_height'])
        coil.add(coil_bottom_right, coil_groove_right, coil_top_right, 
                    coil_top_left, coil_groove_left, coil_bottom_left)

        segment.coil = coil
        segment.add(coil)
        segment.move_to(RIGHT * (i) * params['commu_width'])
        comutator_segments.add(segment)

    comutator_segments.move_to(ORIGIN)
    comutator_segments.t = t
    comutator_segments.add_updater(update_comutator)

    # --- BRUSHS ---
    brush1 = Rectangle(width=params['brush_width'], height=params['height'], fill_color=YELLOW, fill_opacity=1)
    brush1.move_to(UP*comutator_segments[0].get_bottom()[1]+DOWN*params['height']/2 + RIGHT*params['commu_width']*params['num_commu']/4)
    brush1_wire = Line(start=brush1.get_bottom(), end=brush1.get_bottom()+DOWN*0.75, color=RED)
    brush1_connect = Circle(radius=0.1, color=RED).move_to(brush1_wire.get_bottom()+DOWN*0.1)
    brush1_current_arrow = Arrow(start=brush1_connect.get_bottom() + RIGHT*0.2, end=brush1_wire.get_top() + RIGHT*0.2, stroke_width=50, color=RED)
    I1_label = MathTex(r'\vec{I_A}', color=RED).move_to(brush1_current_arrow.get_center()+RIGHT*0.4)

    brush2 = Rectangle(width=params['brush_width'], height=params['height'], fill_color=YELLOW, fill_opacity=1)
    brush2.move_to(UP*comutator_segments[0].get_bottom()[1]+DOWN*params['height']/2 + LEFT*params['commu_width']*params['num_commu']/4)
    brush2_wire = Line(start=brush2.get_bottom(), end=brush2.get_bottom()+DOWN*0.75, color=RED)
    brush2_connect = Circle(radius=0.1, color=RED).move_to(brush2_wire.get_bottom()+DOWN*0.1)
    brush2_current_arrow = Arrow(start=brush2_wire.get_top()+LEFT*0.2, end=brush2_connect.get_bottom()+LEFT*0.2, stroke_width=50, color=RED)
    I2_label = MathTex(r'\vec{I_A}', color=RED).move_to(brush2_current_arrow.get_center()+LEFT*0.4)

    V_arrow = CurvedArrow(start_point=brush1_connect.get_left(), end_point=brush2_connect.get_right(), color=DARK_BLUE, radius=-5)
    V_label = MathTex(r'\vec{U}', color=DARK_BLUE).move_to(V_arrow.get_center()+UP*0.3)

    brushs = VGroup(
        brush1, brush1_wire, brush1_connect,
        brush2, brush2_wire, brush2_connect,
        V_arrow, V_label,
        brush1_current_arrow, I1_label,
        brush2_current_arrow, I2_label,)
    
    # --- MAGNETIC FIELDS ---
    mag_fields = VGroup()
    mag_line1 = DashedLine(start=ORIGIN+UP*3+LEFT*0.6, end=UP*comutator_segments[0].get_bottom()[1]+LEFT*0.6, dash_length=0.1, dashed_ratio=0.5)
    mag_line2 = DashedLine(start=ORIGIN+UP*3+RIGHT*0.6, end=UP*comutator_segments[0].get_bottom()[1]+RIGHT*0.6, dash_length=0.1, dashed_ratio=0.5)
    
    # Position definitions
    mag_fields.label_right_pos  = ORIGIN+UP*3.3+RIGHT*2*params['commu_width'] + params['simulation_offset']
    mag_fields.label_left_pos   = ORIGIN+UP*3.3+LEFT*2*params['commu_width'] + params['simulation_offset']
    mag_fields.symbol_pos = ORIGIN+UP*1 + params['simulation_offset']

    # Values
    mag_fields.mag_label_left   = MathTex("N", color=BLUE).move_to(mag_fields.label_left_pos)
    mag_fields.mag_label_right  = MathTex("S", color=RED).move_to(mag_fields.label_right_pos)
    mag_fields.mag_symbol  = MathTex(r"\otimes", color=BLUE).set_stroke(width=3).scale(scale_factor=2).move_to(mag_fields.symbol_pos)
    B_label = MathTex(r"\vec{B}", color=BLUE).move_to(ORIGIN+UP*1.5)

    mag_fields.add(
        mag_line1, mag_line2,
        mag_fields.mag_label_left, mag_fields.mag_label_right,
        mag_fields.mag_symbol, B_label
    )
    mag_fields.add_updater(lambda x: update_mag_fields(mag_fields, t))

    # --- FINAL ASSEMBLY ---
    simulation = VGroup(
        comutator_segments,
        brushs,
        mag_fields,
    )

    simulation.move_to(params['simulation_offset'])
    return simulation

def update_comutator(mob, dt):
    for seg in mob:
        rect_right = seg.rect.get_center()[0]-params['simulation_offset'][0]
        seg.shift(LEFT * params['speed'] * dt)
        for line in seg.coil:
            if (rect_right-2*params['commu_width'] < (params['commu_width'] + params['brush_width'])/2) and (rect_right-2*params['commu_width'] > (params['commu_width'] - params['brush_width'])/2) or \
            (rect_right+2*params['commu_width'] < (params['commu_width'] + params['brush_width'])/2) and (rect_right+2*params['commu_width'] > (params['commu_width'] - params['brush_width'])/2) or \
            (rect_right-6*params['commu_width'] < (params['commu_width'] + params['brush_width'])/2) and (rect_right-6*params['commu_width'] > (params['commu_width'] - params['brush_width'])/2) or \
            (rect_right+6*params['commu_width'] < (params['commu_width'] + params['brush_width'])/2) and (rect_right+6*params['commu_width'] > (params['commu_width'] - params['brush_width'])/2):
                line.set_color(GREEN)
                continue
            if np.abs(rect_right) <= 2*params['commu_width']:
                line.set_color(ORANGE)
            else:
                line.set_color(BLUE)

        # Wenn Segment links rausläuft → nach rechts setzen
        if rect_right < -8:
            seg.shift(RIGHT * len(mob) * seg.width)

def update_mag_fields(mag_fields, t: ValueTracker):
    current = get_current(t.get_value())

    if current > 0:
        # north right, south left
        new_mag_label_right  = MathTex("N", color=BLUE).move_to(mag_fields.label_right_pos)
        new_mag_label_left  = MathTex("S", color=RED).move_to(mag_fields.label_left_pos)
        new_mag_symbol = MathTex(r"\otimes", color=BLUE).set_stroke(width=3).scale(scale_factor=2*np.abs(current)).move_to(mag_fields.symbol_pos)
    else:
        # north left, south right
        new_mag_label_right  = MathTex("S", color=RED).move_to(mag_fields.label_right_pos)
        new_mag_label_left  = MathTex("N", color=BLUE).move_to(mag_fields.label_left_pos)
        new_mag_symbol = MathTex(r"\odot", color=RED).set_stroke(width=3).scale(scale_factor=2*np.abs(current)).move_to(mag_fields.symbol_pos)

    mag_fields.mag_label_right.become(new_mag_label_right)
    mag_fields.mag_label_left.become(new_mag_label_left)  
    mag_fields.mag_symbol.become(new_mag_symbol)

def create_graphs(t: ValueTracker):        
    def get_ticks(axis):
        time = t.get_value()
        ticks = VGroup()

        ticks_per_T = 4
        max_ticks = int(params['T_show']*ticks_per_T+2)
        for i in range(1, max_ticks):
            x = (i-4*(time*params['freq'])%1)/(params['freq']*4)

            line = Line(
                axis.c2p(x, 0.2),
                axis.c2p(x, -0.2),
                stroke_width=2
            )
            ticks.add(line)

        return ticks
    
    graphs = VGroup()

    # top graph
    source_axis = Axes(
        x_range=[0, 1.1*params['T_show']*params['T'], 5],
        y_range=[-3.5, 3.5, 1],
        x_length=5,
        y_length=3
    ).move_to(RIGHT*4+UP*2)

    source_ticks = always_redraw(lambda: get_ticks(source_axis))

    source_y_label = MathTex("U",", ", "I_A")
    source_y_label[0].set_color(DARK_BLUE)
    source_y_label[1].set_color(WHITE)
    source_y_label[2].set_color(RED)
    source_labels = source_axis.get_axis_labels(MathTex("t"), source_y_label)
    graph_source_U = always_redraw(lambda: source_axis.plot(lambda x: params['scale_U']*get_current(-params['T_show']*params['T']+x+t.get_value()), 
                                                    x_range=[0, params['T_show']*params['T'], params['T_show']/params['steps_per_T']], 
                                                    color=DARK_BLUE))
    U_dot = always_redraw(lambda: Circle(radius=0.03, color=DARK_BLUE, fill_opacity=1).move_to(graph_source_U.get_end()))

    graph_source_I = always_redraw(lambda: source_axis.plot(lambda x: params['scale_I_A']*get_current(-params['T_show']*params['T']+x+t.get_value()), 
                                                    x_range=[0, params['T_show']*params['T'], params['T_show']/params['steps_per_T']], 
                                                    color=RED))
    I_dot = always_redraw(lambda: Circle(radius=0.03, color=RED, fill_opacity=1).move_to(graph_source_I.get_end()))

    top_graph =  VGroup(source_axis, graph_source_U, U_dot, graph_source_I, I_dot, source_labels, source_ticks)
    graphs.add(top_graph)

    def bottom_function(x):
        time = t.get_value()
        cur_time = time+x-params['T_show']*params['T']
        for i in range(len(params['start_times'])):
            if cur_time > params['start_times'][i] and cur_time < params['end_times'][i]:
                return params['scale_I_loop']*get_derivative(get_current, -params['T_show']*params['T']+x+time)
        return 0

    loop_axis = Axes(
        x_range=[0, 1.1*params['T_show']*params['T'], 5],
        y_range=[-3.5, 3.5, 1],
        x_length=5,
        y_length=3
    ).move_to(RIGHT*4+DOWN*2)
    loop_ticks = always_redraw(lambda: get_ticks(loop_axis))
    loop_labels = loop_axis.get_axis_labels(MathTex("t"), MathTex(r"I_{loop}", color=GREEN))
    graph_loop = always_redraw(lambda: loop_axis.plot(lambda x: bottom_function(x), 
                                x_range=[0, params['T_show']*params['T'], params['T_show']/params['steps_per_T']], 
                                color=GREEN))
    loop_dot = always_redraw(lambda: Circle(radius=0.03, color=GREEN, fill_opacity=1).move_to(graph_loop.get_end()))

    bottom_graph = VGroup(loop_labels, loop_axis, graph_loop, loop_dot, loop_ticks)
    graphs.add(bottom_graph)
    return graphs