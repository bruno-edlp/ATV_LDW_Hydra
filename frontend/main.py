import flet as ft
import requests
from datetime import date

API_BASE = "http://localhost:5000/api/water"

# ─── Cores ───────────────────────────────────────────────────────────────────
BLUE_DARK  = "#0D1B2A"
BLUE_MID   = "#1B3A5C"
CYAN       = "#00C9FF"
CYAN_LIGHT = "#80E8FF"
WHITE      = "#F0F8FF"
GRAY       = "#8BAABF"
SUCCESS    = "#22D37A"
ERROR      = "#FF5F6D"
WARN       = "#FFC857"


def build_progress_ring(percentage: float):
    clamped = min(percentage / 100, 1.0)
    color = SUCCESS if clamped >= 1.0 else (WARN if clamped >= 0.5 else CYAN)
    return ft.Stack(
        width=140,
        height=140,
        controls=[
            ft.Container(
                width=140,
                height=140,
                border_radius=70,
                bgcolor=BLUE_MID,
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=2,
                    controls=[
                        ft.Text(
                            f"{percentage:.0f}%",
                            size=28,
                            weight=ft.FontWeight.BOLD,
                            color=color,
                        ),
                        ft.Text("da meta", size=11, color=GRAY),
                    ],
                ),
            )
        ],
    )


def main(page: ft.Page):
    page.title = "Hydra 💧"
    page.bgcolor = BLUE_DARK
    page.padding = 0
    page.scroll = ft.ScrollMode.AUTO
    page.fonts = {"Outfit": "https://fonts.gstatic.com/s/outfit/v11/QGYyz_MVcBeNP4NjuGObqx1XmO1I4TC1C4G-EiAou6Y.woff2"}
    page.theme = ft.Theme(font_family="Outfit")

    # ─── Estado ──────────────────────────────────────────────────────────────
    summary_ref     = ft.Ref[ft.Column]()
    intakes_ref     = ft.Ref[ft.Column]()
    feedback_ref    = ft.Ref[ft.Text]()
    amount_field    = ft.TextField(
        label="Quantidade (ml)",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=BLUE_MID,
        color=WHITE,
        label_style=ft.TextStyle(color=GRAY),
        border_color=CYAN,
        focused_border_color=CYAN_LIGHT,
        width=200,
    )
    note_field = ft.TextField(
        label="Observação (opcional)",
        bgcolor=BLUE_MID,
        color=WHITE,
        label_style=ft.TextStyle(color=GRAY),
        border_color=CYAN,
        focused_border_color=CYAN_LIGHT,
        width=300,
    )
    goal_field = ft.TextField(
        label="Nova meta diária (ml)",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=BLUE_MID,
        color=WHITE,
        label_style=ft.TextStyle(color=GRAY),
        border_color=CYAN,
        focused_border_color=CYAN_LIGHT,
        width=200,
    )
    goal_feedback = ft.Text("", color=SUCCESS, size=13)

    # ─── Helpers ─────────────────────────────────────────────────────────────
    def fetch_summary():
        try:
            r = requests.get(f"{API_BASE}/summary", timeout=5)
            return r.json() if r.ok else None
        except Exception:
            return None

    def fetch_intakes():
        try:
            r = requests.get(f"{API_BASE}/intakes", timeout=5)
            return r.json().get("intakes", []) if r.ok else []
        except Exception:
            return []

    def refresh_summary():
        data = fetch_summary()
        col = summary_ref.current
        col.controls.clear()
        if not data:
            col.controls.append(ft.Text("Não foi possível conectar à API.", color=ERROR))
        else:
            ring = build_progress_ring(data["percentage"])
            col.controls += [
                ft.Text(
                    f"📅 {data['date']}",
                    size=13,
                    color=GRAY,
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[ring],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                    controls=[
                        _stat_card("Consumido", f"{data['total_ml']} ml", CYAN),
                        _stat_card("Meta", f"{data['goal_ml']} ml", WARN),
                        _stat_card("Restante", f"{data['remaining_ml']} ml", GRAY),
                    ],
                ),
                ft.Container(height=4),
                ft.Text(
                    "✅ Meta atingida! Parabéns!" if data["goal_reached"] else "💪 Continue bebendo água!",
                    color=SUCCESS if data["goal_reached"] else CYAN_LIGHT,
                    size=14,
                    text_align=ft.TextAlign.CENTER,
                ),
            ]
        page.update()

    def refresh_intakes():
        intakes = fetch_intakes()
        col = intakes_ref.current
        col.controls.clear()
        if not intakes:
            col.controls.append(ft.Text("Nenhum registro ainda.", color=GRAY, italic=True))
        else:
            for intake in intakes[:20]:
                col.controls.append(
                    ft.Container(
                        margin=ft.margin.only(bottom=6),
                        padding=ft.padding.symmetric(horizontal=16, vertical=10),
                        bgcolor=BLUE_MID,
                        border_radius=10,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Row(
                                    spacing=8,
                                    controls=[
                                        ft.Icon(ft.icons.WATER_DROP, color=CYAN, size=18),
                                        ft.Text(f"{intake['amount_ml']} ml", color=WHITE, size=14, weight=ft.FontWeight.W_600),
                                    ],
                                ),
                                ft.Column(
                                    horizontal_alignment=ft.CrossAxisAlignment.END,
                                    spacing=2,
                                    controls=[
                                        ft.Text(intake["date"], color=GRAY, size=11),
                                        ft.Text(intake.get("note") or "", color=CYAN_LIGHT, size=11, italic=True),
                                    ],
                                ),
                            ],
                        ),
                    )
                )
        page.update()

    def _stat_card(label, value, color):
        return ft.Container(
            padding=ft.padding.symmetric(horizontal=16, vertical=10),
            bgcolor=BLUE_MID,
            border_radius=12,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2,
                controls=[
                    ft.Text(value, size=18, weight=ft.FontWeight.BOLD, color=color),
                    ft.Text(label, size=11, color=GRAY),
                ],
            ),
        )

    # ─── Ações ───────────────────────────────────────────────────────────────
    def on_register(e):
        fb = feedback_ref.current
        raw = amount_field.value.strip() if amount_field.value else ""
        if not raw.isdigit():
            fb.value = "⚠️ Informe uma quantidade válida em ml."
            fb.color = WARN
            page.update()
            return

        payload = {"amount_ml": int(raw)}
        if note_field.value:
            payload["note"] = note_field.value.strip()

        try:
            r = requests.post(f"{API_BASE}/intake", json=payload, timeout=5)
            data = r.json()
            if r.status_code == 201:
                fb.value = f"✅ {data['message']}"
                fb.color = SUCCESS
                amount_field.value = ""
                note_field.value = ""
                refresh_summary()
                refresh_intakes()
            else:
                details = data.get("detalhes", [])
                msg = "; ".join(d["mensagem"] for d in details) if details else data.get("error", "Erro desconhecido.")
                fb.value = f"❌ {msg}"
                fb.color = ERROR
        except Exception:
            fb.value = "❌ Não foi possível conectar à API."
            fb.color = ERROR
        page.update()

    def on_update_goal(e):
        raw = goal_field.value.strip() if goal_field.value else ""
        if not raw.isdigit():
            goal_feedback.value = "⚠️ Informe um valor válido em ml."
            goal_feedback.color = WARN
            page.update()
            return
        try:
            r = requests.post(f"{API_BASE}/goal", json={"goal_ml": int(raw)}, timeout=5)
            data = r.json()
            if r.ok:
                goal_feedback.value = f"✅ {data['message']}"
                goal_feedback.color = SUCCESS
                goal_field.value = ""
                refresh_summary()
            else:
                goal_feedback.value = f"❌ {data.get('error', 'Erro.')}"
                goal_feedback.color = ERROR
        except Exception:
            goal_feedback.value = "❌ Sem conexão com a API."
            goal_feedback.color = ERROR
        page.update()

    def on_refresh(e):
        refresh_summary()
        refresh_intakes()

    # ─── Layout ──────────────────────────────────────────────────────────────
    header = ft.Container(
        padding=ft.padding.symmetric(horizontal=24, vertical=20),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Icon(ft.icons.WATER, color=CYAN, size=28),
                        ft.Text("Hydra", size=26, weight=ft.FontWeight.BOLD, color=WHITE),
                    ],
                ),
                ft.IconButton(
                    icon=ft.icons.REFRESH_ROUNDED,
                    icon_color=CYAN,
                    tooltip="Atualizar",
                    on_click=on_refresh,
                ),
            ],
        ),
    )

    summary_section = ft.Container(
        margin=ft.margin.symmetric(horizontal=20, vertical=8),
        padding=ft.padding.all(20),
        bgcolor=ft.colors.with_opacity(0.5, BLUE_MID),
        border_radius=16,
        border=ft.border.all(1, ft.colors.with_opacity(0.3, CYAN)),
        content=ft.Column(
            ref=summary_ref,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=14,
            controls=[ft.Text("Carregando...", color=GRAY)],
        ),
    )

    form_section = ft.Container(
        margin=ft.margin.symmetric(horizontal=20, vertical=8),
        padding=ft.padding.all(20),
        bgcolor=ft.colors.with_opacity(0.5, BLUE_MID),
        border_radius=16,
        border=ft.border.all(1, ft.colors.with_opacity(0.3, CYAN)),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Text("💧 Registrar consumo", size=16, weight=ft.FontWeight.BOLD, color=WHITE),
                ft.Row(
                    wrap=True,
                    spacing=12,
                    controls=[amount_field, note_field],
                ),
                ft.ElevatedButton(
                    text="Registrar",
                    icon=ft.icons.ADD_CIRCLE_OUTLINE,
                    bgcolor=CYAN,
                    color=BLUE_DARK,
                    on_click=on_register,
                ),
                ft.Text(ref=feedback_ref, value="", size=13),
            ],
        ),
    )

    goal_section = ft.Container(
        margin=ft.margin.symmetric(horizontal=20, vertical=8),
        padding=ft.padding.all(20),
        bgcolor=ft.colors.with_opacity(0.5, BLUE_MID),
        border_radius=16,
        border=ft.border.all(1, ft.colors.with_opacity(0.3, WARN)),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Text("🎯 Atualizar meta diária", size=16, weight=ft.FontWeight.BOLD, color=WHITE),
                ft.Row(
                    spacing=12,
                    controls=[
                        goal_field,
                        ft.ElevatedButton(
                            text="Salvar meta",
                            bgcolor=WARN,
                            color=BLUE_DARK,
                            on_click=on_update_goal,
                        ),
                    ],
                ),
                goal_feedback,
            ],
        ),
    )

    intakes_section = ft.Container(
        margin=ft.margin.symmetric(horizontal=20, vertical=8),
        padding=ft.padding.all(20),
        bgcolor=ft.colors.with_opacity(0.5, BLUE_MID),
        border_radius=16,
        border=ft.border.all(1, ft.colors.with_opacity(0.3, CYAN)),
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text("📋 Histórico de consumo", size=16, weight=ft.FontWeight.BOLD, color=WHITE),
                ft.Column(
                    ref=intakes_ref,
                    spacing=0,
                    controls=[ft.Text("Carregando...", color=GRAY)],
                ),
            ],
        ),
    )

    footer = ft.Container(
        padding=ft.padding.symmetric(vertical=20),
        content=ft.Text(
            "Hydra — Controle seu consumo de água 💧",
            color=GRAY,
            size=12,
            text_align=ft.TextAlign.CENTER,
        ),
        alignment=ft.alignment.center,
    )

    page.add(
        ft.Column(
            spacing=0,
            controls=[
                header,
                summary_section,
                form_section,
                goal_section,
                intakes_section,
                footer,
            ],
        )
    )

    # Carregamento inicial
    refresh_summary()
    refresh_intakes()


ft.app(target=main)
