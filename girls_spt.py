# -*- coding: utf-8 -*-
"""
少女塔科夫 - 游戏启动器
用 Windows 分层窗口（UpdateLayeredWindow）实现逐像素 alpha 透明，
彻底消除紫边/黑边。界面由 PIL 合成一张带真实 alpha 通道的 PNG 后显示。
"""
import os
import sys
import ctypes
import subprocess
from ctypes import wintypes
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# 声明 DPI 感知，让窗口消息坐标与渲染像素坐标一致（避免高 DPI 下点击错位）
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PER_MONITOR_AWARE
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

if getattr(sys, "frozen", False):
    # 打包后：exe 所在目录（用于定位 SPT_Runtime / Greed.exe）
    BASE = os.path.dirname(sys.executable)
    # 打包后：图片资源被 PyInstaller 解压到临时目录 _MEIPASS
    RES = getattr(sys, "_MEIPASS", BASE)
else:
    BASE = os.path.dirname(os.path.abspath(__file__))
    RES = BASE

BG_IMG = os.path.join(RES, "gf2_bg.png")
CHAR_IMG = os.path.join(RES, "gf2_character.png")

SERVER = os.path.join(BASE, "SPT_Runtime", "SPT.Server.exe")
CLIENT = os.path.join(BASE, "SPT_Runtime", "SPT.Launcher.exe")
GREED = os.path.join(BASE, "Greed.exe")
MGEDITOR = os.path.join(BASE, "SPT_Runtime", "user", "mods", "MGMod", "MGModEditor.exe")

# PSD 原始坐标（1890x1417 画布，与 未标题-1.psd 对齐）
PSD_W, PSD_H = 1890, 1417
BG_POS = (388, 510, 872, 546)        # 背景卡片
CHAR_POS = (945, 217, 580, 839)      # 人物立绘
TITLE_POS = (632, 563, 289, 57)      # 少女塔科夫 (华文彩云)
SERVER_POS = (532, 684, 149, 48)     # 服务器 (华文琥珀)
CLIENT_POS = (535, 783, 147, 48)     # 客户端 (华文琥珀)
GMOD_POS = (484, 882, 248, 39)       # GM-Mod (华文琥珀)
EXIT_POS = (537, 970, 127, 39)       # EXIT (华文琥珀)
GREED_POS = (945, 967, 156, 42)      # greed (华文琥珀)

SCALE = 0.87

MIN_X = 388
MAX_X = 945 + 580
MIN_Y = 217
MAX_Y = 510 + 546

WIN_W = int((MAX_X - MIN_X) * SCALE)
WIN_H = int((MAX_Y - MIN_Y) * SCALE)

WHITE = (255, 255, 255, 255)
ACCENT = (255, 224, 138, 255)

FONT_CAIYUN = "C:/Windows/Fonts/STCAIYUN.TTF"
FONT_HUPO = "C:/Windows/Fonts/STHUPO.TTF"
FONT_DUNGEON = "C:/Windows/Fonts/dungeon.TTF"


def sx(v):
    return int(v * SCALE)


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", size)


def render_frame(hover=None):
    """合成完整界面帧，返回 PIL RGBA 图像。hover 为当前悬停的按钮名。"""
    canvas = Image.new("RGBA", (WIN_W, WIN_H), (0, 0, 0, 0))

    # 1. 背景卡片（圆角）
    bg = Image.open(BG_IMG).convert("RGBA")
    bw, bh = sx(BG_POS[2]), sx(BG_POS[3])
    bg = bg.resize((bw, bh), Image.LANCZOS)
    bx, by = sx(BG_POS[0] - MIN_X), sx(BG_POS[1] - MIN_Y)
    canvas.paste(bg, (bx, by), bg)

    # 2. 人物立绘（已带白边）
    ch = Image.open(CHAR_IMG).convert("RGBA")
    cw, chh = sx(CHAR_POS[2]), sx(CHAR_POS[3])
    ch = ch.resize((cw, chh), Image.LANCZOS)
    cx, cy = sx(CHAR_POS[0] - MIN_X), sx(CHAR_POS[1] - MIN_Y)
    canvas.paste(ch, (cx, cy), ch)

    # 3. 文字
    draw = ImageDraw.Draw(canvas)

    def text_at(pos, string, font, color, dy=0):
        x = sx(pos[0] - MIN_X)
        y = sx(pos[1] - MIN_Y) + dy
        draw.text((x, y), string, font=font, fill=color)

    text_at(TITLE_POS, "少女塔科夫",
            load_font(FONT_CAIYUN, sx(58)), WHITE)
    text_at(SERVER_POS, "服务器",
            load_font(FONT_HUPO, sx(58)),
            ACCENT if hover == "服务器" else WHITE)
    text_at(CLIENT_POS, "客户端",
            load_font(FONT_HUPO, sx(58)),
            ACCENT if hover == "客户端" else WHITE)
    # Dungeon 字体在 PIL 中 ascent 较大，需上移对齐 PSD 视觉位置
    text_at(GMOD_POS, "GM-Mod",
            load_font(FONT_DUNGEON, sx(58)),
            ACCENT if hover == "GM-Mod" else WHITE, dy=-11)
    text_at(EXIT_POS, "EXIT",
            load_font(FONT_DUNGEON, sx(58)),
            ACCENT if hover == "EXIT" else WHITE, dy=-12)
    text_at(GREED_POS, "greed",
            load_font(FONT_DUNGEON, sx(52)),
            ACCENT if hover == "greed" else WHITE, dy=0)

    return canvas


# 按钮点击区域（缩放后坐标）
BTN_RECTS = {
    "服务器": (sx(SERVER_POS[0] - MIN_X), sx(SERVER_POS[1] - MIN_Y),
               sx(SERVER_POS[2]), sx(SERVER_POS[3])),
    "客户端": (sx(CLIENT_POS[0] - MIN_X), sx(CLIENT_POS[1] - MIN_Y),
               sx(CLIENT_POS[2]), sx(CLIENT_POS[3])),
    "GM-Mod": (sx(GMOD_POS[0] - MIN_X), sx(GMOD_POS[1] - MIN_Y),
               sx(GMOD_POS[2]), sx(GMOD_POS[3])),
    "EXIT": (sx(EXIT_POS[0] - MIN_X), sx(EXIT_POS[1] - MIN_Y),
             sx(EXIT_POS[2]), sx(EXIT_POS[3])),
    "greed": (sx(GREED_POS[0] - MIN_X), sx(GREED_POS[1] - MIN_Y),
              sx(GREED_POS[2]), sx(GREED_POS[3])),
}


def launch(path, need_console=False):
    try:
        kwargs = dict(cwd=os.path.dirname(path))
        if os.name == "nt":
            kwargs["creationflags"] = (subprocess.CREATE_NEW_CONSOLE
                                       if need_console else 0)
        subprocess.Popen([path], **kwargs)
    except Exception as e:
        print("启动失败", path, e)


class LayeredWindow:
    """使用 UpdateLayeredWindow 的逐像素透明窗口。"""

    def __init__(self):
        self.user32 = ctypes.windll.user32
        self.gdi32 = ctypes.windll.gdi32

        # 设置函数签名
        self.user32.RegisterClassW.argtypes = [ctypes.c_void_p]
        self.user32.CreateWindowExW.argtypes = [
            wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
            wintypes.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE,
            wintypes.LPVOID]
        self.user32.CreateWindowExW.restype = wintypes.HWND
        self.user32.DefWindowProcW.argtypes = [
            wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        self.user32.DefWindowProcW.restype = ctypes.c_long
        self.user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
        self.user32.GetWindowLongW.restype = ctypes.c_long
        self.user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
        self.user32.SetWindowLongW.restype = ctypes.c_long

        self.hwnd = None
        self.bitmap = None
        self.old_obj = None
        self.memdc = None
        self.screendc = None

        self.hover = None
        self.dragging = False
        self.drag_ox = 0
        self.drag_oy = 0

        self._create_window()
        self._render()
        # 分层内容渲染完成后再显示窗口
        self.user32.ShowWindow(self.hwnd, 5)  # SW_SHOW
        self.user32.UpdateWindow(self.hwnd)
        # 启动时前置一次获得焦点（非持续置顶，不影响后续游戏全屏）
        try:
            self.user32.SetForegroundWindow(self.hwnd)
            self.user32.BringWindowToTop(self.hwnd)
        except Exception:
            pass

        # 系统托盘
        self._init_tray()

        # 窗口图标（任务栏 / Alt+Tab 显示人物图）
        self._set_window_icon()

    def _create_window(self):
        # 手动定义 WNDCLASSW 结构体
        class WNDCLASSW(ctypes.Structure):
            _fields_ = [
                ("style", ctypes.c_uint),
                ("lpfnWndProc", ctypes.c_void_p),
                ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int),
                ("hInstance", ctypes.c_void_p),
                ("hIcon", ctypes.c_void_p),
                ("hCursor", ctypes.c_void_p),
                ("hbrBackground", ctypes.c_void_p),
                ("lpszMenuName", ctypes.c_wchar_p),
                ("lpszClassName", ctypes.c_wchar_p),
            ]

        wndproc = ctypes.WINFUNCTYPE(
            ctypes.c_long, wintypes.HWND, wintypes.UINT,
            wintypes.WPARAM, wintypes.LPARAM)
        self._wndproc_cb = wndproc(self._wndproc)

        wc = WNDCLASSW()
        wc.lpfnWndProc = ctypes.cast(self._wndproc_cb, ctypes.c_void_p)
        wc.hInstance = ctypes.windll.kernel32.GetModuleHandleW(None)
        wc.lpszClassName = "GFL2Launcher"
        self.user32.RegisterClassW(ctypes.byref(wc))

        # WS_EX_LAYERED(分层透明) | WS_EX_APPWINDOW(任务栏显示)  —— 不加 TOPMOST，避免进游戏后仍置顶
        exstyle = 0x00080000 | 0x00040000
        self.hwnd = self.user32.CreateWindowExW(
            exstyle, "GFL2Launcher", "少女塔科夫 启动器",
            0x80000000,  # WS_POPUP
            100, 100, WIN_W, WIN_H, None, None,
            wc.hInstance, None)

        # 显式强制任务栏按钮：确保 WS_EX_APPWINDOW 生效、去掉可能的 TOOLWINDOW 位
        GWL_EXSTYLE = -20
        cur = self.user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
        cur = (cur | 0x00040000) & ~0x00000080  # 置 APPWINDOW，清 TOOLWINDOW
        self.user32.SetWindowLongW(self.hwnd, GWL_EXSTYLE, cur)

        sw = self.user32.GetSystemMetrics(0)
        sh = self.user32.GetSystemMetrics(1)
        x = (sw - WIN_W) // 2
        y = (sh - WIN_H) // 2
        self.user32.SetWindowPos(self.hwnd, None, x, y, WIN_W, WIN_H, 0x0020)

    def _render(self):
        img = render_frame(self.hover)
        # PIL -> HBITMAP (带 alpha)
        data = img.tobytes("raw", "BGRA")
        self.screendc = self.user32.GetDC(None)
        self.memdc = self.gdi32.CreateCompatibleDC(self.screendc)

        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_ = [
                ("biSize", ctypes.c_uint32),
                ("biWidth", ctypes.c_int32),
                ("biHeight", ctypes.c_int32),
                ("biPlanes", ctypes.c_uint16),
                ("biBitCount", ctypes.c_uint16),
                ("biCompression", ctypes.c_uint32),
                ("biSizeImage", ctypes.c_uint32),
                ("biXPelsPerMeter", ctypes.c_int32),
                ("biYPelsPerMeter", ctypes.c_int32),
                ("biClrUsed", ctypes.c_uint32),
                ("biClrImportant", ctypes.c_uint32),
            ]

        class BITMAPINFO(ctypes.Structure):
            _fields_ = [
                ("bmiHeader", BITMAPINFOHEADER),
                ("bmiColors", ctypes.c_uint32 * 1),
            ]

        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = WIN_W
        bmi.bmiHeader.biHeight = -WIN_H  # top-down
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = 0  # BI_RGB

        self.bitmap = self.gdi32.CreateDIBSection(
            self.memdc, ctypes.byref(bmi), 0, None, None, 0)
        self.gdi32.SetDIBits(
            self.memdc, self.bitmap, 0, WIN_H, data, ctypes.byref(bmi), 0)
        self.old_obj = self.gdi32.SelectObject(self.memdc, self.bitmap)

        pt_src = wintypes.POINT(0, 0)
        size = wintypes.SIZE(WIN_W, WIN_H)

        class BLENDFUNCTION(ctypes.Structure):
            _fields_ = [
                ("BlendOp", ctypes.c_byte),
                ("BlendFlags", ctypes.c_byte),
                ("SourceConstantAlpha", ctypes.c_byte),
                ("AlphaFormat", ctypes.c_byte),
            ]

        blend = BLENDFUNCTION(0, 0, 255, 1)  # AC_SRC_ALPHA = 1

        self.user32.UpdateLayeredWindow(
            self.hwnd, self.screendc, None, ctypes.byref(size),
            self.memdc, ctypes.byref(pt_src), 0, ctypes.byref(blend), 2)

    def _wndproc(self, hwnd, msg, wparam, lparam):
        WM_LBUTTONDOWN = 0x0201
        WM_LBUTTONUP = 0x0202
        WM_MOUSEMOVE = 0x0200
        WM_MOUSELEAVE = 0x02A3
        WM_NCHITTEST = 0x0084
        WM_DESTROY = 0x0002

        if msg == WM_NCHITTEST:
            # 按钮文字区域返回 HTCLIENT，让点击消息正常传递；
            # 其他区域返回 HTCAPTION，允许拖拽窗口
            x = lparam & 0xFFFF
            y = (lparam >> 16) & 0xFFFF
            # 转成客户区坐标（lparam 是屏幕坐标）
            rect = wintypes.RECT()
            self.user32.GetWindowRect(self.hwnd, ctypes.byref(rect))
            cx = x - rect.left
            cy = y - rect.top
            if self._hit(cx, cy):
                return 0x0001  # HTCLIENT，正常传递点击
            return 0x0002  # HTCAPTION，允许拖拽

        if msg == WM_LBUTTONDOWN:
            x = lparam & 0xFFFF
            y = (lparam >> 16) & 0xFFFF
            name = self._hit(x, y)
            if name:
                if name == "服务器":
                    launch(SERVER, need_console=True)
                elif name == "客户端":
                    launch(CLIENT)
                elif name == "GM-Mod":
                    launch(MGEDITOR)
                elif name == "EXIT":
                    self._quit()
                elif name == "greed":
                    launch(GREED)
            return 0

        if msg == WM_MOUSEMOVE:
            x = lparam & 0xFFFF
            y = (lparam >> 16) & 0xFFFF
            name = self._hit(x, y)
            if name != self.hover:
                self.hover = name
                self._render()
                self._track_leave()
            return 0

        if msg == WM_MOUSELEAVE:
            if self.hover:
                self.hover = None
                self._render()
            return 0

        if msg == WM_DESTROY:
            self.user32.PostQuitMessage(0)
            return 0

        # 托盘消息
        if msg == self.WM_TRAYICON:
            self._on_tray(lparam)
            return 0

        return self.user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _hit(self, x, y):
        for name, (rx, ry, rw, rh) in BTN_RECTS.items():
            if rx <= x <= rx + rw and ry <= y <= ry + rh:
                return name
        return None

    def _track_leave(self):
        tme = ctypes.create_string_buffer(16)
        ctypes.memmove(tme, ctypes.c_uint32(16), 4)
        ctypes.memmove(ctypes.byref(tme, 4), ctypes.c_uint32(0x0002), 4)
        ctypes.memmove(ctypes.byref(tme, 8), ctypes.c_void_p(self.hwnd), 8)
        self.user32.TrackMouseEvent(tme)

    # ---------- 系统托盘 ----------
    WM_TRAYICON = 0x0400 + 1
    NIM_ADD = 0x00000000
    NIM_MODIFY = 0x00000001
    NIM_DELETE = 0x00000002
    NIF_MESSAGE = 0x00000001
    NIF_ICON = 0x00000002
    NIF_TIP = 0x00000004
    WM_LBUTTONUP_TRAY = 0x0202
    WM_RBUTTONUP = 0x0205

    def _init_tray(self):
        """创建托盘图标"""
        self.tray_icon = self._load_tray_icon()

        class NOTIFYICONDATAW(ctypes.Structure):
            _fields_ = [
                ("cbSize", ctypes.c_uint32),
                ("hWnd", wintypes.HWND),
                ("uID", ctypes.c_uint32),
                ("uFlags", ctypes.c_uint32),
                ("uCallbackMessage", ctypes.c_uint32),
                ("hIcon", ctypes.c_void_p),
                ("szTip", ctypes.c_wchar * 128),
                ("dwState", ctypes.c_uint32),
                ("dwStateMask", ctypes.c_uint32),
                ("szInfo", ctypes.c_wchar * 256),
                ("uVersion", ctypes.c_uint32),
                ("szInfoTitle", ctypes.c_wchar * 64),
                ("dwInfoFlags", ctypes.c_uint32),
                ("guidItem", ctypes.c_byte * 16),
                ("hBalloonIcon", ctypes.c_void_p),
            ]

        self._nid_type = NOTIFYICONDATAW
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        nid.uFlags = self.NIF_MESSAGE | self.NIF_ICON | self.NIF_TIP
        nid.uCallbackMessage = self.WM_TRAYICON
        nid.hIcon = self.tray_icon
        nid.szTip = "少女塔科夫 启动器"
        self._nid = nid
        self.shell32 = ctypes.windll.shell32
        self.shell32.Shell_NotifyIconW(self.NIM_ADD, ctypes.byref(nid))

    def _make_hicon(self, size):
        """从人物立绘生成指定尺寸的 HICON（供托盘/窗口/任务栏使用）"""
        img = Image.open(CHAR_IMG).convert("RGBA")
        img = img.resize((size, size), Image.LANCZOS)
        data = img.tobytes("raw", "BGRA")

        bmi = self._make_bitmapinfo(size, size)
        hdc = self.user32.GetDC(None)
        memdc = self.gdi32.CreateCompatibleDC(hdc)
        bmp = self.gdi32.CreateDIBSection(memdc, bmi, 0, None, None, 0)
        self.gdi32.SetDIBits(memdc, bmp, 0, size, data, bmi, 0)
        old = self.gdi32.SelectObject(memdc, bmp)

        mask = self.gdi32.CreateBitmap(size, size, 1, 1, None)
        maskdc = self.gdi32.CreateCompatibleDC(hdc)
        oldmask = self.gdi32.SelectObject(maskdc, mask)

        class ICONINFO(ctypes.Structure):
            _fields_ = [
                ("fIcon", ctypes.c_int),
                ("xHotspot", ctypes.c_uint32),
                ("yHotspot", ctypes.c_uint32),
                ("hbmMask", ctypes.c_void_p),
                ("hbmColor", ctypes.c_void_p),
            ]
        ii = ICONINFO(1, 0, 0, mask, bmp)
        hicon = self.user32.CreateIconIndirect(ctypes.byref(ii))

        self.gdi32.SelectObject(memdc, old)
        self.gdi32.SelectObject(maskdc, oldmask)
        self.gdi32.DeleteDC(memdc)
        self.gdi32.DeleteDC(maskdc)
        self.user32.ReleaseDC(None, hdc)
        return hicon

    def _load_tray_icon(self):
        """从人物立绘生成托盘图标（HICON）"""
        try:
            return self._make_hicon(32)
        except Exception as e:
            print("托盘图标生成失败：", e)
            return None

    def _set_window_icon(self):
        """给窗口设置大/小图标，让任务栏与 Alt+Tab 显示人物图"""
        try:
            big = self._make_hicon(32)
            small = self._make_hicon(16)
            self.user32.SendMessageW(self.hwnd, 0x0080, 1, big)   # WM_SETICON ICON_BIG
            self.user32.SendMessageW(self.hwnd, 0x0080, 0, small)  # WM_SETICON ICON_SMALL
        except Exception as e:
            print("窗口图标设置失败：", e)

    def _make_bitmapinfo(self, w, h):
        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_ = [
                ("biSize", ctypes.c_uint32),
                ("biWidth", ctypes.c_int32),
                ("biHeight", ctypes.c_int32),
                ("biPlanes", ctypes.c_uint16),
                ("biBitCount", ctypes.c_uint16),
                ("biCompression", ctypes.c_uint32),
                ("biSizeImage", ctypes.c_uint32),
                ("biXPelsPerMeter", ctypes.c_int32),
                ("biYPelsPerMeter", ctypes.c_int32),
                ("biClrUsed", ctypes.c_uint32),
                ("biClrImportant", ctypes.c_uint32),
            ]
        class BITMAPINFO(ctypes.Structure):
            _fields_ = [
                ("bmiHeader", BITMAPINFOHEADER),
                ("bmiColors", ctypes.c_uint32 * 1),
            ]
        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = w
        bmi.bmiHeader.biHeight = -h
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = 0
        return bmi

    def _on_tray(self, lparam):
        """处理托盘鼠标事件"""
        if lparam == self.WM_RBUTTONUP:
            self._show_tray_menu()
        elif lparam == self.WM_LBUTTONUP_TRAY:
            # 左键点击：显示/隐藏主窗口
            if self.user32.IsWindowVisible(self.hwnd):
                self.user32.ShowWindow(self.hwnd, 0)  # 隐藏
            else:
                self.user32.ShowWindow(self.hwnd, 5)
                self.user32.SetForegroundWindow(self.hwnd)

    def _show_tray_menu(self):
        """显示托盘右键菜单"""
        menu = self.user32.CreatePopupMenu()
        self.user32.AppendMenuW(menu, 0x00000000, 1, "启动服务器")
        self.user32.AppendMenuW(menu, 0x00000000, 2, "启动客户端")
        self.user32.AppendMenuW(menu, 0x00000000, 3, "启动 Greed")
        self.user32.AppendMenuW(menu, 0x00000000, 6, "打开 MG-Mod 编辑器")
        self.user32.AppendMenuW(menu, 0x00000800, 0, "")  # 分隔线
        self.user32.AppendMenuW(menu, 0x00000000, 4, "显示/隐藏窗口")
        self.user32.AppendMenuW(menu, 0x00000000, 5, "退出")

        # 获取鼠标位置
        pt = wintypes.POINT()
        self.user32.GetCursorPos(ctypes.byref(pt))
        self.user32.SetForegroundWindow(self.hwnd)
        cmd = self.user32.TrackPopupMenu(
            menu, 0x0002 | 0x0100, pt.x, pt.y, 0, self.hwnd, None)
        self.user32.PostMessageW(self.hwnd, 0x0000, 0, 0)
        self.user32.DestroyMenu(menu)

        if cmd == 1:
            launch(SERVER, need_console=True)
        elif cmd == 2:
            launch(CLIENT)
        elif cmd == 3:
            launch(GREED)
        elif cmd == 6:
            launch(MGEDITOR)
        elif cmd == 4:
            if self.user32.IsWindowVisible(self.hwnd):
                self.user32.ShowWindow(self.hwnd, 0)
            else:
                self.user32.ShowWindow(self.hwnd, 5)
        elif cmd == 5:
            self._quit()

    def _quit(self):
        """退出程序"""
        self.shell32.Shell_NotifyIconW(self.NIM_DELETE, ctypes.byref(self._nid))
        self.user32.PostQuitMessage(0)

    def run(self):
        msg = wintypes.MSG()
        while self.user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            self.user32.TranslateMessage(ctypes.byref(msg))
            self.user32.DispatchMessageW(ctypes.byref(msg))


if __name__ == "__main__":
    win = LayeredWindow()
    win.run()
