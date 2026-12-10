## 选项按钮 · 按下态（2026-11-20）
##
## 背景：Ren'Py 8.5.3 的 Button/textbutton 只发 idle / hover / insensitive 三种样式
##   前缀（displayable.py:364-379、behavior.py:1091-1099），没有 activate 视觉态；
##   ImageButton 的 activate_ 子图也没有任何触发器。⇒「按下内凹」必须自己补。
##
## 做法：Button 子类。按住鼠标左键时把整条压暗并在顶部压出一道内阴影，松开即复原；
##   不改布局、不改样式表，因此不会波及其他按钮，也不影响 hover 亮金描边。
##   键盘/手柄激活不闪现按下态——动作会立刻结束交互，闪一下反而像卡帧。
##
## 2026-11-20 首版。真机验证：探针截图 + 像素采样见当日日志。

init -1 python:
    import pygame

    class PressButton(renpy.display.behavior.Button):
        """在原生 Button 之上补一个「按下」视觉态。"""

        _pressed = False

        def _set_pressed(self, value):
            if value == self._pressed:
                return
            self._pressed = value
            renpy.display.render.redraw(self, 0)

        def event(self, ev, x, y, st):
            # map_event 同时认真实鼠标事件与探针的 queue_event("mousedown_1")
            if renpy.display.behavior.map_event(ev, "mousedown_1"):
                if self.is_focused():
                    self._set_pressed(True)
            elif renpy.display.behavior.map_event(ev, "mouseup_1"):
                self._set_pressed(False)

            return super(PressButton, self).event(ev, x, y, st)

        def unfocus(self, default=False):
            # 按住后拖出按钮：焦点丢了也要复原，否则会一直「按着」
            self._set_pressed(False)
            super(PressButton, self).unfocus(default)

        def render(self, width, height, st, at):
            rv = super(PressButton, self).render(width, height, st, at)

            if not self._pressed:
                return rv

            w = int(rv.width)
            h = int(rv.height)

            out = renpy.display.render.Render(w, h)
            out.blit(rv, (0, 0))

            ## 整体压暗：浅了看不出，深了像禁用。取 23% 黑。
            shade = renpy.display.render.render(
                Solid("#0000003a"), w, h, st, at)
            out.blit(shade, (0, 0))

            ## 顶部 4px 内阴影：读作「陷进去」，而不是「整块往下挪」。
            inset = renpy.display.render.render(
                Solid("#0000008a"), w, 4, st, at)
            out.blit(inset, (0, 0))

            ## 底部 1px 金色返光：内凹的下缘受光，补足厚度感。
            bevel = renpy.display.render.render(
                Solid("#b8924a5a"), w, 1, st, at)
            out.blit(bevel, (0, h - 1))

            return out

    def choice_press_button(caption, action):
        """构造一条选项按钮：Text 子节点 + 原生 Button 语义（焦点/键盘/TTS）。"""
        label = renpy.text.text.Text(
            caption,
            style="choice_button_text",
            size=int(gui.choice_button_text_size * preferences.text_size_scale),
        )

        return PressButton(
            label,
            style="choice_button",
            clicked=action,
            hovered=Function(play_ui_sfx, "hover"),
        )
