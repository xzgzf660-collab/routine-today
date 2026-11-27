# -*- coding: utf-8 -*-
"""
روتيني اليوم - نسخة مصححة لـ Pydroid 3
المكتبات: kivy, arabic-reshaper, python-bidi==0.4.2
ملاحظة: التذكير يعمل أثناء فتح التطبيق فقط.
"""

import json
import os
from datetime import datetime, date

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, RoundedRectangle

import arabic_reshaper
from bidi.algorithm import get_display

ARABIC_FONT = next((p for p in (
    "/system/fonts/NotoNaskhArabicUI-Regular.ttf",
    "/system/fonts/NotoNaskhArabic-Regular.ttf",
    "/system/fonts/NotoSansArabic-Regular.ttf",
    "/system/fonts/DroidSansFallback.ttf",
) if os.path.exists(p)), "")

DARK_GREEN = (0.08, 0.25, 0.20, 1)
GREEN = (0.15, 0.39, 0.30, 1)
CREAM = (0.96, 0.94, 0.87, 1)
LIGHT_CREAM = (0.99, 0.98, 0.94, 1)
TEXT_DARK = (0.12, 0.18, 0.15, 1)
WHITE = (1, 1, 1, 1)
RED = (0.65, 0.20, 0.17, 1)

DAYS = ["الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"]


def ar(value):
    value = str(value)
    try:
        return get_display(arabic_reshaper.reshape(value))
    except Exception:
        return value


def today_day_index():
    return (datetime.now().weekday() + 1) % 7


class RoutineTodayApp(App):
    def build(self):
        self.title = "روتيني اليوم"
        Window.clearcolor = CREAM
        self.data_file = os.path.join(self.user_data_dir, "routine_today_data.json")
        self.data = self.load_data()
        self.selected_day = today_day_index()
        self.notified = set()

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        with root.canvas.before:
            Color(*CREAM)
            self.bg = RoundedRectangle(pos=root.pos, size=root.size, radius=[dp(12)])
        root.bind(pos=self._update_bg, size=self._update_bg)

        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(72), spacing=dp(2))
        title = Label(text=ar("روتيني اليوم"), font_name=ARABIC_FONT, font_size="25sp",
                      bold=True, color=WHITE, size_hint_y=0.65)
        subtitle = Label(text=ar("نظّم يومك وحقق أهدافك"), font_name=ARABIC_FONT, font_size="13sp",
                         color=(0.88, 0.91, 0.86, 1), size_hint_y=0.35)
        with header.canvas.before:
            Color(*DARK_GREEN)
            self.header_bg = RoundedRectangle(pos=header.pos, size=header.size, radius=[dp(12)])
        header.bind(pos=lambda w, p: setattr(self.header_bg, "pos", p),
                    size=lambda w, s: setattr(self.header_bg, "size", s))
        header.add_widget(title)
        header.add_widget(subtitle)
        root.add_widget(header)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        self.content = BoxLayout(orientation="vertical", size_hint_y=None,
                                 spacing=dp(9), padding=[dp(2), dp(4), dp(2), dp(12)])
        self.content.bind(minimum_height=self.content.setter("height"))
        self.scroll.add_widget(self.content)
        root.add_widget(self.scroll)

        self.render()
        Clock.schedule_interval(self.check_reminders, 20)
        return root

    def _update_bg(self, widget, *_):
        self.bg.pos = widget.pos
        self.bg.size = widget.size

    def load_data(self):
        default = {
            "start_date": date.today().isoformat(),
            "end_date": "",
            "goals": [],
            "tasks": {str(i): [] for i in range(7)},
            "events": {str(i): [] for i in range(7)}
        }
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                for key, value in default.items():
                    if key not in loaded:
                        loaded[key] = value
                for i in range(7):
                    loaded.setdefault("tasks", {}).setdefault(str(i), [])
                    loaded.setdefault("events", {}).setdefault(str(i), [])
                return loaded
        except Exception:
            pass
        return default

    def save_data(self):
        try:
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.show_message("تعذر حفظ البيانات: " + str(e))

    def shaped_label(self, text, size=15, color=TEXT_DARK, bold=False, height=None):
        return Label(text=ar(text), font_name=ARABIC_FONT, font_size=f"{size}sp",
                     color=color, bold=bold, halign="right", valign="middle",
                     size_hint_y=None, height=dp(height or 34))

    def section(self, name):
        box = BoxLayout(orientation="vertical", size_hint_y=None,
                        spacing=dp(6), padding=dp(9))
        box.bind(minimum_height=box.setter("height"))
        with box.canvas.before:
            Color(*LIGHT_CREAM)
            bg = RoundedRectangle(pos=box.pos, size=box.size, radius=[dp(10)])
        box.bind(pos=lambda w, p: setattr(bg, "pos", p),
                 size=lambda w, s: setattr(bg, "size", s))
        box.add_widget(self.shaped_label(name, 17, DARK_GREEN, True, 32))
        return box

    def make_input(self, hint, text="", multiline=False):
        return TextInput(text=text, hint_text=ar(hint), font_name=ARABIC_FONT,
                         multiline=multiline, size_hint_y=None,
                         height=dp(42 if not multiline else 76), font_size="15sp",
                         foreground_color=TEXT_DARK, cursor_color=DARK_GREEN,
                         background_normal="", background_active="",
                         background_color=(1, 1, 1, 1),
                         padding=[dp(9), dp(9), dp(9), dp(7)], halign="right")

    def make_button(self, text, callback, color=GREEN, height=40):
        btn = Button(text=ar(text), font_name=ARABIC_FONT, size_hint_y=None,
                     height=dp(height), background_normal="", background_down="",
                     background_color=color, color=WHITE, font_size="14sp", bold=True)
        btn.bind(on_release=callback)
        return btn

    def render(self):
        self.content.clear_widgets()

        dates = self.section("مدة الروتين")
        dates.add_widget(self.shaped_label("تاريخ البداية (YYYY-MM-DD)", 13))
        self.start_input = self.make_input("مثال: 2026-11-27", self.data.get("start_date", ""))
        dates.add_widget(self.start_input)
        dates.add_widget(self.shaped_label("تاريخ النهاية (اختياري)", 13))
        self.end_input = self.make_input("مثال: 2026-12-27", self.data.get("end_date", ""))
        dates.add_widget(self.end_input)
        dates.add_widget(self.make_button("حفظ التواريخ وحساب المدة", self.save_dates))
        dates.add_widget(self.shaped_label(self.duration_text(), 13, GREEN, True, 30))
        self.content.add_widget(dates)

        goals = self.section("الأهداف الرئيسية للروتين")
        self.goal_input = self.make_input("اكتب هدفاً جديداً")
        goals.add_widget(self.goal_input)
        goals.add_widget(self.make_button("+ إضافة هدف", self.add_goal))
        for idx, goal in enumerate(self.data["goals"]):
            row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(5))
            row.add_widget(self.shaped_label("• " + goal, 14, TEXT_DARK, False, 36))
            row.add_widget(self.make_button("حذف", lambda _, i=idx: self.delete_goal(i), RED, 34))
            goals.add_widget(row)
        self.content.add_widget(goals)

        tasks = self.section("مهام الروتين")
        tasks.add_widget(self.shaped_label("المهام الخاصة بيوم " + DAYS[self.selected_day],
                                           14, GREEN, True))
        self.task_input = self.make_input("اكتب مهمة جديدة")
        tasks.add_widget(self.task_input)
        tasks.add_widget(self.make_button("+ إضافة مهمة", self.add_task))
        day_tasks = self.data["tasks"].get(str(self.selected_day), [])
        if not day_tasks:
            tasks.add_widget(self.shaped_label("لا توجد مهام لهذا اليوم", 13))
        for idx, task in enumerate(day_tasks):
            row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(5))
            row.add_widget(self.shaped_label("• " + task, 14, TEXT_DARK, False, 36))
            row.add_widget(self.make_button("حذف", lambda _, i=idx: self.delete_task(i), RED, 34))
            tasks.add_widget(row)
        self.content.add_widget(tasks)

        events = self.section("أحداث روتين اليوم")
        days_row = GridLayout(cols=4, size_hint_y=None, height=dp(88), spacing=dp(4))
        for i, day in enumerate(DAYS):
            color = DARK_GREEN if i == self.selected_day else (0.72, 0.72, 0.66, 1)
            days_row.add_widget(self.make_button(day, lambda _, n=i: self.select_day(n), color, 40))
        events.add_widget(days_row)
        events.add_widget(self.shaped_label("أضف حدثاً لليوم المحدد", 14, GREEN, True))

        self.event_name = self.make_input("اسم الحدث (مثال: مذاكرة الفيزياء)")
        self.event_start = self.make_input("وقت البداية بصيغة 13:00")
        self.event_end = self.make_input("وقت النهاية بصيغة 14:30")
        self.event_reminder = self.make_input("وقت التنبيه بالدقائق قبل الحدث (مثال: 0 أو 10)")
        events.add_widget(self.event_name)
        events.add_widget(self.event_start)
        events.add_widget(self.event_end)
        events.add_widget(self.event_reminder)
        events.add_widget(self.make_button("+ إضافة حدث", self.add_event))

        day_events = self.data["events"].get(str(self.selected_day), [])
        total_minutes = 0
        if not day_events:
            events.add_widget(self.shaped_label("لا توجد أحداث لهذا اليوم", 13))
        for idx, event in enumerate(day_events):
            duration = self.event_duration(event.get("start", ""), event.get("end", ""))
            total_minutes += duration
            desc = (event.get("name", "") + " | " + event.get("start", "") +
                    " - " + event.get("end", "") + " | المستغرق: " + self.minutes_text(duration))
            row = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(5))
            row.add_widget(self.shaped_label(desc, 12, TEXT_DARK, False, 52))
            row.add_widget(self.make_button("حذف", lambda _, i=idx: self.delete_event(i), RED, 36))
            events.add_widget(row)
        events.add_widget(self.shaped_label(
            "إجمالي زمن أحداث اليوم: " + self.minutes_text(total_minutes),
            14, GREEN, True, 34))
        self.content.add_widget(events)
        self.content.add_widget(self.shaped_label("بياناتك محفوظة على هذا الجهاز", 12, GREEN, False, 28))

    def duration_text(self):
        start, end = self.data.get("start_date", ""), self.data.get("end_date", "")
        if not start:
            return "أدخل تاريخ البداية لحساب المدة"
        try:
            d1 = date.fromisoformat(start)
            if not end:
                return f"مدة الروتين حتى اليوم: {max((date.today() - d1).days + 1, 1)} يوم"
            d2 = date.fromisoformat(end)
            return f"مدة الروتين: {max((d2 - d1).days + 1, 0)} يوم"
        except Exception:
            return "صيغة التاريخ غير صحيحة"

    def save_dates(self, *_):
        start, end = self.start_input.text.strip(), self.end_input.text.strip()
        try:
            date.fromisoformat(start)
            if end:
                date.fromisoformat(end)
        except Exception:
            self.show_message("اكتب التاريخ بالصيغة YYYY-MM-DD")
            return
        self.data["start_date"], self.data["end_date"] = start, end
        self.save_data()
        self.render()

    def add_goal(self, *_):
        value = self.goal_input.text.strip()
        if value:
            self.data["goals"].append(value)
            self.save_data()
            self.render()

    def delete_goal(self, index):
        if 0 <= index < len(self.data["goals"]):
            self.data["goals"].pop(index)
            self.save_data()
            self.render()

    def add_task(self, *_):
        value = self.task_input.text.strip()
        if value:
            self.data["tasks"][str(self.selected_day)].append(value)
            self.save_data()
            self.render()

    def delete_task(self, index):
        items = self.data["tasks"][str(self.selected_day)]
        if 0 <= index < len(items):
            items.pop(index)
            self.save_data()
            self.render()

    def select_day(self, day):
        self.selected_day = day
        self.render()

    def add_event(self, *_):
        name = self.event_name.text.strip()
        start = self.event_start.text.strip()
        end = self.event_end.text.strip()
        reminder_text = self.event_reminder.text.strip() or "0"

        if not name:
            self.show_message("اكتب اسم الحدث أولاً")
            return
        try:
            datetime.strptime(start, "%H:%M")
            datetime.strptime(end, "%H:%M")
            reminder = int(reminder_text)
            if reminder < 0:
                raise ValueError()
        except Exception:
            self.show_message("تأكد من الوقت مثل 13:00 ومن دقائق التنبيه")
            return

        event = {"name": name, "start": start, "end": end,
                 "reminder": reminder, "day": self.selected_day}
        self.data["events"][str(self.selected_day)].append(event)
        self.save_data()
        self.render()
        self.show_message("تمت إضافة الحدث وحفظه")

    def delete_event(self, index):
        items = self.data["events"][str(self.selected_day)]
        if 0 <= index < len(items):
            items.pop(index)
            self.save_data()
            self.render()

    @staticmethod
    def event_duration(start, end):
        try:
            a = datetime.strptime(start, "%H:%M")
            b = datetime.strptime(end, "%H:%M")
            minutes = int((b - a).total_seconds() / 60)
            return minutes if minutes >= 0 else minutes + 24 * 60
        except Exception:
            return 0

    @staticmethod
    def minutes_text(minutes):
        return f"{minutes // 60} ساعة و{minutes % 60} دقيقة"

    def check_reminders(self, _dt):
        now = datetime.now()
        current_day = today_day_index()
        for event in self.data["events"].get(str(current_day), []):
            try:
                start = datetime.strptime(event["start"], "%H:%M").time()
                reminder = int(event.get("reminder", 0))
                event_dt = datetime.combine(now.date(), start)
                remind_at = event_dt.timestamp() - reminder * 60
                key = (now.date().isoformat(), event.get("name"), event["start"])
                if key not in self.notified and now.timestamp() >= remind_at:
                    if now.timestamp() <= event_dt.timestamp() + 60:
                        self.notified.add(key)
                        self.show_message("موعد الحدث: " + event.get("name", ""))
            except Exception:
                continue

    def show_message(self, message):
        # إصلاح المشكلة: جعل خلفية النافذة كريمية حتى يظهر النص الداكن بوضوح.
        content = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(12))
        msg = Label(
            text=ar(message),
            font_name=ARABIC_FONT,
            font_size="17sp",
            color=TEXT_DARK,
            halign="center",
            valign="middle",
            size_hint_y=1
        )
        content.add_widget(msg)

        popup = Popup(
            title=ar("تنبيه"),
            title_font=ARABIC_FONT,
            title_color=DARK_GREEN,
            title_size="18sp",
            content=content,
            size_hint=(0.88, 0.34),
            auto_dismiss=True,
            background="",
            background_color=LIGHT_CREAM,
            separator_color=GREEN
        )
        content.add_widget(self.make_button("حسناً", lambda *_: popup.dismiss(), DARK_GREEN, 42))
        popup.open()


if __name__ == "__main__":
    RoutineTodayApp().run()
