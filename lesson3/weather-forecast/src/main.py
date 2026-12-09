import os
import re
import flet as ft
import requests


def get_prefecture_list():
    url = "https://www.jma.go.jp/bosai/common/const/area.json"
    res = requests.get(url).json()
    offices = res["offices"]

    pref_map = {}

    for code, info in offices.items():
        if code in ("014030", "460040"):
            continue

        if code.startswith("01"):
            pref_key = "010000"
            pref_name = "北海道"
        elif code.startswith("46"):
            pref_key = "460100"
            pref_name = "鹿児島県"
        elif code.startswith("47"):
            pref_key = "471000"
            pref_name = "沖縄県"
        else:
            pref_key = code
            pref_name = info["name"]

        if pref_key not in pref_map:
            pref_map[pref_key] = {"name": pref_name, "codes": []}
        pref_map[pref_key]["codes"].append(code)

    pref_list = [
        (key, data["name"], sorted(data["codes"])) for key, data in pref_map.items()
    ]
    pref_list.sort(key=lambda x: x[0])
    return pref_list


def format_weather_text(raw_text):
    text = re.sub(r"\s+", " ", raw_text.replace(" ", " ")).strip()
    parts = text.split(" ")

    if "では" in parts:
        idx = parts.index("では")
        split_pos = max(1, idx - 1)
        main_weather = "".join(parts[:split_pos]).replace("所により", " 所により").strip()
        sub_note = "".join(parts[split_pos:]).replace("所により", " 所により").strip()
        return main_weather, sub_note

    return "".join(parts).replace("所により", " 所により").strip(), ""


def get_weather_data(area_codes):
    date_str = ""
    all_results = []

    for code in area_codes:
        url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
        res = requests.get(url).json()

        time_series = res[0]["timeSeries"]
        weather_ts = time_series[0]
        pop_ts = time_series[1] if len(time_series) > 1 else {"areas": []}
        temp_ts = time_series[2] if len(time_series) > 2 else {"areas": []}

        if not date_str:
            date_str = weather_ts["timeDefines"][0][:10]

        for i, area_data in enumerate(weather_ts["areas"]):
            area_name = area_data["area"]["name"]
            main_weather, sub_note = format_weather_text(area_data["weathers"][0])
            icon_code = area_data["weatherCodes"][0]

            pop_str = "--"
            if i < len(pop_ts["areas"]):
                pops = pop_ts["areas"][i].get("pops", [])
                if pops:
                    pop_str = f"{pops[0]}%"

            temp_str = "気温データなし"
            if i < len(temp_ts["areas"]):
                t_area = temp_ts["areas"][i]
                city_name = t_area["area"]["name"]
                temps = t_area.get("temps", [])
                if len(temps) >= 2:
                    if temps[0] == temps[1]:
                        temp_str = f"{city_name}: 最高 {temps[1]}℃"
                    else:
                        temp_str = f"{city_name}: 最低 {temps[0]}℃ / 最高 {temps[1]}℃"
                elif len(temps) == 1:
                    temp_str = f"{city_name}: {temps[0]}℃"

            all_results.append({
                "name": area_name,
                "weather": main_weather,
                "note": sub_note,
                "icon": icon_code,
                "pop": pop_str,
                "temp": temp_str,
            })

    return date_str, all_results


def build_weather_icon(icon_code):
    base_dir = os.path.join(os.path.dirname(__file__), "assets", "weather")
    local_path = os.path.join(base_dir, f"{icon_code}.svg")

    if os.path.exists(local_path):
        icon_widget = ft.Image(src=f"weather/{icon_code}.svg", width=60, height=60)
    else:
        first_map = {"1": "100", "2": "200", "3": "300", "4": "400"}
        last_map = {
            "1": "100",
            "2": "200",
            "3": "300",
            "4": "300",
            "5": "400",
            "6": "400",
            "7": "400",
            "8": "400",
        }
        main_icon = first_map.get(icon_code[0], "100")
        sub_icon = last_map.get(icon_code[-1])

        if sub_icon and sub_icon != main_icon:
            icon_widget = ft.Row(
                [
                    ft.Image(src=f"weather/{main_icon}.svg", width=38, height=38),
                    ft.Icon(ft.Icons.ARROW_FORWARD, size=14, color=ft.Colors.BLUE_GREY_300),
                    ft.Image(src=f"weather/{sub_icon}.svg", width=38, height=38),
                ],
                spacing=3,
                tight=True,
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )
        else:
            icon_widget = ft.Image(src=f"weather/{main_icon}.svg", width=60, height=60)

    return ft.Container(
        content=icon_widget,
        width=124,
        height=76,
        padding=ft.Padding.symmetric(horizontal=6),
        bgcolor="#F8FAFC",
        border_radius=12,
        alignment=ft.Alignment.CENTER,
    )


def build_info_badge(icon_name, text, text_color, bg_color):
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon_name, size=15, color=text_color),
                ft.Text(text, size=12, weight=ft.FontWeight.W_600, color=text_color),
            ],
            spacing=5,
            tight=True,
        ),
        padding=ft.Padding.symmetric(horizontal=10, vertical=5),
        bgcolor=bg_color,
        border_radius=20,
    )


def main(page: ft.Page):
    page.title = "気象庁 天気予報アプリ"
    page.window.width = 740
    page.window.height = 660
    page.padding = 24
    page.bgcolor = "#F1F5F9"
    page.scroll = ft.ScrollMode.AUTO

    pref_list = get_prefecture_list()
    code_lookup = {key: codes for key, _, codes in pref_list}
    date_badge = ft.Text("", size=14, weight=ft.FontWeight.W_600, color=ft.Colors.BLUE_GREY_600)
    result_container = ft.Column(spacing=12)

    def load_weather(selected_key):
        if not selected_key:
            return

        result_container.controls = [
            ft.Container(
                content=ft.Row(
                    [ft.ProgressRing(width=24, height=24), ft.Text("最新の天気データを取得中...", size=14)],
                    spacing=12,
                ),
                padding=20,
            )
        ]
        page.update()

        try:
            target_codes = code_lookup[selected_key]
            date_str, areas = get_weather_data(target_codes)
            date_badge.value = f"対象日: {date_str}"

            cards = []
            for area in areas:
                details = [
                    ft.Text(
                        area["name"],
                        size=17,
                        weight=ft.FontWeight.BOLD,
                        color="#1E293B",
                    ),
                    ft.Text(
                        area["weather"],
                        size=14,
                        color="#334155",
                    ),
                ]
                if area["note"]:
                    details.append(
                        ft.Text(
                            f"※ {area['note']}",
                            size=12,
                            color="#64748B",
                        )
                    )
                details.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                build_info_badge(
                                    ft.Icons.WATER_DROP,
                                    f"降水確率 {area['pop']}",
                                    "#0369A1",
                                    "#E0F2FE",
                                ),
                                build_info_badge(
                                    ft.Icons.THERMOSTAT,
                                    area["temp"],
                                    "#C2410C",
                                    "#FFEDD5",
                                ),
                            ],
                            spacing=10,
                            wrap=True,
                        ),
                        margin=ft.Margin.only(top=4),
                    )
                )

                cards.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                build_weather_icon(area["icon"]),
                                ft.Column(details, spacing=5, expand=True),
                            ],
                            spacing=18,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=16,
                        border_radius=14,
                        bgcolor=ft.Colors.WHITE,
                        border=ft.Border.all(1, "#E2E8F0"),
                        shadow=ft.BoxShadow(
                            spread_radius=0,
                            blur_radius=8,
                            color="#0F172A0D",
                            offset=ft.Offset(0, 2),
                        ),
                    )
                )

            result_container.controls = cards

        except Exception:
            result_container.controls = [
                ft.Container(
                    content=ft.Text(
                        "天気データの取得に失敗しました。通信環境を確認して再度お試しください。",
                        color=ft.Colors.RED_700,
                    ),
                    padding=16,
                    bgcolor="#FEF2F2",
                    border_radius=10,
                )
            ]

        page.update()

    dropdown = ft.Dropdown(
        label="都道府県を選択",
        width=260,
        value="130000",
        bgcolor=ft.Colors.WHITE,
        border=ft.OutlineInputBorder(border_radius=10),
        options=[
            ft.dropdown.Option(key=key, text=name) for key, name, _ in pref_list
        ],
        on_select=lambda e: load_weather(dropdown.value),
    )

    header = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.WB_SUNNY_ROUNDED, color="#F59E0B", size=28),
                        ft.Text(
                            "気象庁 天気予報",
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color="#0F172A",
                        ),
                    ],
                    spacing=10,
                ),
                ft.Row(
                    [
                        dropdown,
                        date_badge,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=14,
        ),
        padding=20,
        bgcolor=ft.Colors.WHITE,
        border_radius=16,
        border=ft.Border.all(1, "#E2E8F0"),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=10,
            color="#0F172A0D",
            offset=ft.Offset(0, 2),
        ),
    )

    page.add(
        header,
        ft.Container(height=6),
        result_container,
    )

    load_weather(dropdown.value)


if __name__ == "__main__":
    ft.run(main)