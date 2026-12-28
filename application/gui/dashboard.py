"""Standalone NiceGUI dashboard reading the versioned synthetic JSON fixture."""
from __future__ import annotations

import json
import os

from nicegui import ui

from simulation_data import FIXTURE, load

DATASET = load()
SAMPLES = DATASET['samples']
DT = DATASET['sample_interval_s']
METRICS = [
    ('relative_humidity_pct', 'Air humidity', '% RH', 'water_drop', '#54b7e6', 2),
    ('soil_water_content_pct', 'Soil moisture', '% VWC', 'grass', '#66d3a0', 2),
    ('temperature_c', 'Air temperature', '°C', 'thermostat', '#f6b46b', 2),
    ('co2_ppm', 'CO₂ concentration', 'ppm', 'air', '#b9a1fa', 1),
]
AXIS_COLORS = {'outer_axis': '#68d6b0', 'inner_axis': '#7cafff'}

ui.add_css('''
:root { color-scheme: dark; }
body, .nicegui-content { background: #0a111b; color: #e9f2f9; }
.nicegui-content { padding: 0; gap: 0; min-height: 100vh; }
.shell { max-width: 1480px; margin: 0 auto; width: 100%; padding: 26px 32px 40px; }
.header { border-bottom: 1px solid #253747; background: #101b28; }
.topbar { max-width: 1480px; width: 100%; margin: auto; padding: 16px 32px; }
.panel { width: 100%; min-width: 0; background: #111d2b !important; border: 1px solid #27394b; border-radius: 14px; box-shadow: none !important; }
.muted { color: #9daec1; }
.kicker { color: #98b1c5; font-size: 11px; letter-spacing: .11em; font-weight: 600; }
.metric-value { font-size: 29px; font-weight: 650; line-height: 1.1; letter-spacing: -0.04em; font-variant-numeric: tabular-nums; }
.grid-metrics { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; width: 100%; }
.grid-charts { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; width: 100%; }
.grid-bottom { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr); gap: 14px; width: 100%; }
.stat-row { border-bottom: 1px solid #233344; padding: 9px 0; }
.stat-row:last-child { border: none; }
.status-pill { background: #443312; color: #ffd88b; padding: 6px 12px; border-radius: 999px; font-weight: 600; font-size: 11px; letter-spacing: .04em; }
.json-view { background: #0b1520; color: #a5d1d7; border-radius: 9px; padding: 14px; width: 100%; max-height: 310px; overflow: auto; font-family: monospace; font-size: 11px; white-space: pre; }
.q-field--outlined .q-field__control { border-radius: 8px; }
@media(max-width: 850px) { .grid-metrics { grid-template-columns: repeat(2,minmax(0,1fr)); } .grid-bottom { grid-template-columns: 1fr; } .shell,.topbar { padding: 18px; } }
@media(max-width: 560px) { .grid-charts { grid-template-columns: 1fr; } .metric-value { font-size: 24px; } .shell,.topbar { padding: 12px; } }
''', shared=True)


def chart_options(series: list[tuple[str, str]]) -> dict:
    return {
        'backgroundColor': 'transparent',
        'animation': False,
        'color': [c for _, c in series],
        'grid': {'left': 56, 'right': 14, 'top': 32 if len(series) > 1 else 12, 'bottom': 34},
        'legend': {'show': len(series) > 1, 'top': 0, 'textStyle': {'color': '#b5c8da'}},
        'tooltip': {'trigger': 'axis'},
        'xAxis': {'type': 'value', 'name': 's', 'nameLocation': 'end', 'nameGap': 5,
                  'axisLabel': {'color': '#a6b7c7'}, 'axisLine': {'lineStyle': {'color': '#3d5267'}},
                  'splitLine': {'show': False}, 'minInterval': 1},
        'yAxis': {'type': 'value', 'scale': True,
                  'axisLabel': {'color': '#a6b7c7'},
                  'splitLine': {'lineStyle': {'color': '#253749'}}},
        'series': [{'name': name, 'type': 'line', 'data': [], 'showSymbol': False,
                    'lineStyle': {'width': 2.3}, 'areaStyle': {'opacity': .08},
                    'emphasis': {'focus': 'series'}} for name, _ in series],
    }


@ui.page('/')
def dashboard() -> None:
    ui.dark_mode(True)
    state = {'index': min(30, len(SAMPLES) - 1), 'running': True}
    metric_labels = {}
    env_charts = {}
    axis_labels = {}

    with ui.element('div').classes('header w-full'):
        with ui.row().classes('topbar items-center justify-between'):
            with ui.row().classes('items-center gap-3'):
                with ui.element('div').classes('bg-teal-900 rounded-xl p-2'):
                    ui.icon('science', size='28px').style('color:#8aebc1')
                with ui.column().classes('gap-0'):
                    ui.label('GRASP').classes('text-xl font-bold tracking-wider')
                    ui.label('Clinostat control centre').classes('text-xs muted')
            with ui.row().classes('items-center gap-3'):
                ui.label('SIMULATION').classes('status-pill')
                ui.label('Local JSON replay • No hardware connected').classes('muted text-xs')

    with ui.column().classes('shell gap-5'):
        with ui.row().classes('items-start justify-between w-full'):
            with ui.column().classes('gap-1'):
                ui.label('Experiment overview').classes('text-3xl font-semibold')
                ui.label('Environmental telemetry and dual-axis rotation').classes('muted text-sm')
            with ui.row().classes('items-center gap-2'):
                ui.button('Download JSON', icon='download', on_click=lambda: ui.download(FIXTURE.read_bytes(), filename=FIXTURE.name, media_type="application/json")).props('outline no-caps color=teal-3')
        with ui.card().classes('panel p-4 gap-3'):
            with ui.row().classes('w-full items-center justify-between'):
                with ui.column().classes('gap-1'):
                    ui.label('DATA REPLAY').classes('kicker')
                    replay_text = ui.label('').classes('text-lg font-medium')
                with ui.row().classes('items-center gap-2'):
                    ui.button('Reset', icon='restart_alt', on_click=lambda: reset()).props('flat no-caps color=blue-grey-3')
                    ui.button('Step', icon='skip_next', on_click=lambda: step()).props('outline no-caps color=blue-grey-3')
                    play_btn = ui.button('Pause', icon='pause', on_click=lambda: toggle()).props('unelevated no-caps color=teal-7')
                    speed_select = ui.select(options={'1x': '1×', '2x': '2×', '5x': '5×', '10x': '10×'}, value='2x', label='Replay speed').props('dense outlined dark').classes('w-28')
            progress = ui.linear_progress(value=0, color='teal-4').props('rounded size=5px')
            timing = ui.label('').classes('muted text-xs')
        ui.label('Environment').classes('text-xl font-semibold')
        with ui.element('div').classes('grid-metrics'):
            for key, label, unit, icon, color, digits in METRICS:
                with ui.card().classes('panel p-4 gap-2'):
                    with ui.row().classes('w-full items-center justify-between'):
                        ui.label(label).classes('muted text-sm font-medium')
                        ui.icon(icon, size='23px').style(f'color:{color}')
                    with ui.row().classes('items-baseline gap-2'):
                        metric_labels[key] = ui.label('—').classes('metric-value')
                        ui.label(unit).classes('muted text-xs')
        with ui.element('div').classes('grid-charts'):
            for key, label, unit, icon, color, digits in METRICS:
                with ui.card().classes('panel p-4 gap-1'):
                    with ui.row().classes('w-full justify-between items-center'):
                        ui.label(f'{label} trend').classes('text-sm font-medium')
                        ui.label(unit).classes('muted text-xs')
                    env_charts[key] = ui.echart(chart_options([(label, color)])).classes('w-full h-44')
        ui.label('Rotation system').classes('text-xl font-semibold')
        with ui.element('div').classes('grid-bottom'):
            with ui.card().classes('panel p-4 gap-2'):
                with ui.row().classes('items-center justify-between w-full'):
                    ui.label('Motor speed').classes('text-base font-medium')
                    ui.label('rev/min').classes('muted text-xs')
                motor_chart = ui.echart(chart_options([('Outer axis', AXIS_COLORS['outer_axis']), ('Inner axis', AXIS_COLORS['inner_axis'])])).classes('w-full h-60')
            with ui.card().classes('panel p-4 gap-2'):
                ui.label('Axis measurements').classes('text-base font-medium')
                with ui.row().classes('w-full items-center justify-between text-xs muted'):
                    ui.label('Measurement').classes('flex-1')
                    ui.label('Outer axis').style(f'color:{AXIS_COLORS["outer_axis"]}').classes('w-28 text-right')
                    ui.label('Inner axis').style(f'color:{AXIS_COLORS["inner_axis"]}').classes('w-28 text-right')
                for field, title, fmt in [
                    ('target_rpm', 'Target (rev/min)', '.2f'),
                    ('speed_rpm', 'Speed (rev/min)', '.3f'),
                    ('angle_deg', 'Angle (°)', '.1f'),
                    ('angular_velocity_rad_s', 'Angular velocity (rad/s)', '.5f'),
                    ('radius_m', 'Assumed radius (m)', '.2f'),
                    ('centripetal_acceleration_m_s2', 'Axis acceleration (m/s²)', '.6f'),
                ]:
                    with ui.row().classes('stat-row w-full items-center gap-2'):
                        ui.label(title).classes('muted text-xs flex-1')
                        for axis in AXIS_COLORS:
                            axis_labels[(axis, field)] = (ui.label('—').classes('text-sm font-mono w-28 text-right'), fmt)
                ui.label('Axis acceleration = rω² at an assumed radius; not net acceleration or simulated gravity.').classes('muted text-xs')
        with ui.expansion('Current telemetry JSON', icon='data_object').classes('panel'):
            ui.label('One sample — the payload the gateway can provide in a future integration.').classes('muted text-xs')
            packet = ui.label('').classes('json-view')
        ui.label('Synthetic data for interface testing only. VWC represents volumetric water content, not raw ADC counts. No commands are sent to machinery.').classes('muted text-xs')

    def render() -> None:
        index = state['index']
        row = SAMPLES[index]
        history = SAMPLES[max(0, index - 59):index + 1]
        for key, _, _, _, _, digits in METRICS:
            metric_labels[key].set_text(f'{row["environment"][key]:.{digits}f}')
            chart = env_charts[key]
            chart.options['series'][0]['data'] = [[r['elapsed_s'], r['environment'][key]] for r in history]
            chart.update()
        for j, axis in enumerate(AXIS_COLORS):
            motor_chart.options['series'][j]['data'] = [[r['elapsed_s'], r['mechanics'][axis]['speed_rpm']] for r in history]
        motor_chart.update()
        for (axis, field), (label, fmt) in axis_labels.items():
            label.set_text(format(row['mechanics'][axis][field], fmt))
        packet.set_text(json.dumps(row, indent=2, ensure_ascii=False))
        progress.set_value(index / (len(SAMPLES) - 1))
        replay_text.set_text(f'Sample {index + 1:03d} / {len(SAMPLES)}')
        timing.set_text(f'Elapsed {row["elapsed_s"]:.0f} s / {SAMPLES[-1]["elapsed_s"]:.0f} s  •  Sample interval {DT:g} s  •  Last {len(history)} samples displayed')
        play_btn.set_text('Pause' if state['running'] else 'Play')
        play_btn.props('icon=pause' if state['running'] else 'icon=play_arrow')

    def advance(n: int = 1) -> None:
        state['index'] = min(state['index'] + n, len(SAMPLES) - 1)
        if state['index'] == len(SAMPLES) - 1:
            state['running'] = False
        render()

    def toggle() -> None:
        if state['index'] == len(SAMPLES) - 1:
            state['index'] = 0
        state['running'] = not state['running']
        render()

    def reset() -> None:
        state.update(index=0, running=False)
        render()

    def step() -> None:
        state['running'] = False
        advance()

    def tick() -> None:
        if state['running']:
            advance(int(speed_select.value.rstrip('x')))

    render()
    ui.timer(DT, tick)


if __name__ == '__main__':
    ui.run(title='GRASP | Clinostat simulation', host=os.getenv('GUI_HOST', '127.0.0.1'),
           port=int(os.getenv('GUI_PORT', '8080')), reload=False, show=False)
