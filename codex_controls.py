"""Operate the active Codex sidebar and composer picker through Windows UI Automation."""
import re
import time
import unicodedata

import win32gui
from comtypes import COMError
from windows_mcp import uia

import ai_chat
from desktop import DesktopActionError


def descendants(control, depth):
    return (item for item, _ in uia.WalkControl(control, maxDepth=depth))


def only(items, reason):
    matches = list(items)
    if len(matches) != 1:
        raise DesktopActionError(reason)
    return matches[0]


def normalized(text):
    return re.sub(r"[-－\s]", "", unicodedata.normalize("NFKC", text).casefold())


def thread_rows(doc):
    sidebar = only((c for c in descendants(doc, 25) if c.AutomationId == "app-shell-sidebar"),
                   "请展开 Codex 侧栏，再说一次。")
    rows = []
    for section in descendants(sidebar, 12):
        if "group/nav-section" not in section.ClassName.split():
            continue
        headers = [c for c in descendants(section, 3) if c.ControlTypeName == "ButtonControl"
                   and "group/section-toggle" in c.ClassName.split()]
        if len(headers) != 1:
            continue
        header = headers[0]
        if "expanded=false" in str(header.GetPropertyValue(30102)).split(";"):
            continue
        group = {"Pinned": "置顶", "Recent": "最近", "Recents": "最近"}.get(header.Name, header.Name)
        index = 0
        for row in descendants(section, 30):
            if row.ControlTypeName == "GroupControl" and row.Name and "cursor-interaction" in row.ClassName.split():
                index += 1
                rows.append((group, index, row))
    return rows


def select_thread(rows, command):
    if "title" in command:
        found = [entry for entry in rows if entry[2].Name.strip() == command["title"].strip()]
    else:
        found = [entry for entry in rows if entry[:2] == (command.get("group"), command.get("index"))]
    if len(found) > 1:
        choices = "、".join(f"{group}第{index}个" for group, index, _ in found)
        raise DesktopActionError(f"有多个同名会话：{choices}。请说“切到最近第几个”或指定置顶序号。")
    row = only(found, "展开的列表里没找到这个会话，请核对完整标题、分组或序号。")[2]
    if "rowId" in command and (list(row.GetRuntimeId()) != command["rowId"] or row.Name != command["expectedTitle"]):
        raise DesktopActionError("候选会话已变化，请重新指定。")
    return row


def switch_thread(doc, command, check):
    rows = thread_rows(doc)
    if "title" in command:
        choices = [(g, i, r) for g, i, r in rows if r.Name.strip() == command["title"].strip()]
        if len(choices) > 1:
            options = [{"group":g, "index":i, "expectedTitle":r.Name, "rowId":list(r.GetRuntimeId())}
                       for g, i, r in choices]
            labels = "、".join(f"{n}. {g}第{i}个" for n, (g, i, _) in enumerate(choices, 1))
            return {"status":"choices", "options":options, "message":f"有同名会话：{labels}。请说“选第几个”。"}
    row = select_thread(rows, command)
    key, title = list(row.GetRuntimeId()), row.Name
    check()
    latest = select_thread(thread_rows(doc), command)
    if list(latest.GetRuntimeId()) != key or latest.Name != title:
        raise DesktopActionError("侧栏顺序已变化，请重新说一次。")
    if "current=page" not in str(latest.GetPropertyValue(30102)).split(";"):
        action = latest.GetPattern(uia.PatternId.InvokePattern)
        if not action:
            raise DesktopActionError("目标会话没有提供可调用的打开动作。")
        check()
        action.pattern.Invoke()
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        check(same_thread=False)
        try:
            current = ai_chat.conversation("Codex", doc)
        except COMError:
            # Chromium can retire a row during the navigation render.
            current = None
        if current and current[-2:] == [key, title]:
            return f"当前会话是「{title}」。"
        time.sleep(.12)
    raise DesktopActionError("已选择会话，未能核对当前标题，请查看侧栏。")


LEVELS = (("轻度", "低", "低档", "low"), ("中", "中等", "medium"), ("高", "深度", "high"),
          ("极高", "超高", "xhigh"), ("Max", "最大"), ("Ultra", "最高", "极限"))


def rank(name):
    return next((i for i, names in enumerate(LEVELS) if normalized(name) in map(normalized, names)), None)


def picker_button(doc):
    return only((c for c in descendants(doc, 45) if c.ControlTypeName == "ButtonControl"
                 and not c.IsOffscreen and re.match(r"^GPT[-\s]?\d", c.Name, re.I)
                 and "haspopup=menu" in str(c.GetPropertyValue(30102)).split(";")),
                "未能找到唯一的 Codex 模型选择器。")


def matching_menu(doc, names):
    menus = [c for c in descendants(doc, 45) if c.ControlTypeName == "MenuControl"
             and not c.IsOffscreen and c.Name in names]
    return menus[0] if len(menus) == 1 else None


def await_menu(doc, names, check):
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        check()
        menu = matching_menu(doc, names)
        if menu:
            return menu
        time.sleep(.08)
    raise DesktopActionError("Codex 没有显示预期的选择菜单。")


def switch_picker(doc, cmd, check):
    picker = picker_button(doc)
    original = picker.Name
    menu_names = {"选择推理强度", "Select reasoning effort", original}
    check()
    picker.Click()
    try:
        menu = await_menu(doc, menu_names, check)
        model_item = only((c for c in descendants(menu, 8) if c.ControlTypeName == "MenuItemControl"
                           and c.Name in ("选择模型", "Select model")), "未能定位模型选项。")

        def current_settings():
            labels = [c.Name for c in descendants(model_item, 4) if c.ControlTypeName == "TextControl"]
            if len(labels) != 2:
                raise DesktopActionError("未能读取当前模型和思考程度。")
            return labels

        model, level = current_settings()
        expected_model, expected_level = model, None
        if cmd["kind"] == "model":
            check()
            model_item.Click()
            options_menu = await_menu(doc, {original}, check)
            options = [c for c in descendants(options_menu, 9) if c.ControlTypeName == "RadioButtonControl"
                       and c.IsEnabled and not c.IsOffscreen]
            option = only((c for c in options if normalized(c.Name) == normalized(cmd["value"])),
                          "菜单里没有唯一匹配的可用模型，请说出完整模型名。")
            expected_model = option.Name
            if normalized(model) != normalized(expected_model):
                check()
                option.Click()
        else:
            initial = rank(level)
            value = cmd["value"]
            if initial is None:
                raise DesktopActionError("无法识别当前思考程度。")
            target = initial + 1 if value == "up" else initial - 1 if value == "down" else rank(value)
            if target is None or not 0 <= target < len(LEVELS):
                raise DesktopActionError(f"当前为{level}，目标档位不可用。")
            slider = only((c for c in descendants(menu, 8) if c.ControlTypeName == "MenuItemControl"
                           and c.Name in ("强度", "Intensity", "Effort")), "未能定位思考强度控件。")
            for _ in range(len(LEVELS)):
                current = rank(current_settings()[1])
                if current == target:
                    break
                if current is None:
                    raise DesktopActionError("未能核对当前档位。")
                check()
                slider.SetFocus()
                if not slider.HasKeyboardFocus:
                    raise DesktopActionError("无法聚焦思考强度控件。")
                uia.SendKeys("{Right}" if current < target else "{Left}")
                time.sleep(.12)
                if rank(current_settings()[1]) == current:
                    raise DesktopActionError(f"此模型无法继续调整，当前为{current_settings()[1]}。")
            expected_level = target
    finally:
        # Dismiss only the scoped picker; never send Escape to another app/chat.
        check()
        if matching_menu(doc, menu_names):
            uia.SendKeys("{Esc}")
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        check()
        label = picker_button(doc).Name
        model_name, _, label_level = label.rpartition(" ")
        if normalized(model_name) == normalized(expected_model) and (expected_level is None or rank(label_level) == expected_level):
            return f"当前模型为 {model_name}，思考程度为{label_level}。"
        time.sleep(.12)
    raise DesktopActionError("选择已操作，未能核对最终设置，请查看模型按钮。")


def switch(editor, command):
    doc = editor.document
    initial = ai_chat.conversation("Codex", doc)

    def check(same_thread=True):
        if not initial or win32gui.GetForegroundWindow() != editor.hwnd:
            raise DesktopActionError("请回到刚才的 Codex 窗口再试。")
        if same_thread and ai_chat.conversation("Codex", doc) != initial:
            raise DesktopActionError("当前对话已变化，操作已停止。")

    check()
    if command["kind"] == "thread":
        message = switch_thread(doc, command, check)
    elif command["kind"] in ("model", "effort"):
        message = switch_picker(doc, command, check)
    else:
        raise DesktopActionError("未知的 Codex 切换动作。")
    if isinstance(message, dict):
        return message
    return {"status": "confirmed", "level": "success", "message": message}
