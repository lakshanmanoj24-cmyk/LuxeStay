import tkinter as tk
from tkinter import ttk, messagebox
import random
import mysql.connector
from mysql.connector import Error

# ==========================================
# 🐬 MYSQL DATABASE CONFIGURATION & INITIALIZER
# ==========================================
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root" 
}
DB_NAME = "luxestay_db"

def get_connection():
    return mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_NAME
    )

def init_database():
    try:
        server_conn = mysql.connector.connect(**DB_CONFIG)
        cursor = server_conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.close()
        server_conn.close()

        # 2. Create tables
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                room_id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) UNIQUE NOT NULL,
                type VARCHAR(50) NOT NULL,
                price VARCHAR(50) NOT NULL,
                status VARCHAR(20) DEFAULT 'Available'
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id VARCHAR(20) PRIMARY KEY,
                room_name VARCHAR(100) NOT NULL,
                guest_name VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                checkin DATE NOT NULL,
                checkout DATE NOT NULL,
                guests VARCHAR(20) DEFAULT '2 Guests',
                FOREIGN KEY (room_name) REFERENCES rooms(name) ON UPDATE CASCADE ON DELETE CASCADE
            )
        """)

        # 3. Seed default rooms if empty
        cursor.execute("SELECT COUNT(*) FROM rooms")
        if cursor.fetchone()[0] == 0:
            default_rooms = [
                ("Astral Presidential Suite", "Penthouse", "₹18,500/n", "Available"),
                ("Velvet Lilac Chamber", "Deluxe King", "₹12,000/n", "Available"),
                ("Amethyst Sky Villa", "Luxury Villa", "₹15,200/n", "Available"),
                ("Nebula Glass Pod 01", "Smart Studio", "₹8,500/n", "Available"),
                ("Nebula Glass Pod 02", "Smart Studio", "₹8,500/n", "Available"),
            ]
            cursor.executemany("INSERT INTO rooms (name, type, price, status) VALUES (%s, %s, %s, %s)", default_rooms)
            conn.commit()

        cursor.close()
        conn.close()
    except Error as e:
        messagebox.showerror("Database Error", f"\n{e}\n\n")

# Run DB initialization at startup
init_database()

# ==========================================
# 🎨 PALETTE
# ==========================================
C_BG          = "#FFF8F0"
C_CARD        = "#FFFFFF"
C_CARD_HOVER  = "#F8E1CA"
C_SURFACE     = "#FFE5D0"
C_BORDER      = "#F0BE95"
C_ACCENT      = "#E48D6B"
C_PURPLE      = "#EA8C63"
C_LILAC       = "#F49059"
C_LILAC_LIGHT = "#FFCD8F"
C_TEXT        = "#3A261F"
C_MUTED       = "#F67C48"
C_AVAIL_BG    = "#0D3322"
C_AVAIL_FG    = "#4EFA8B"
C_BOOKED_BG   = "#3D1322"
C_BOOKED_FG   = "#FF5376"

FONT_MAIN = "Segoe UI"

root = tk.Tk()
root.title("LUXESTAY ✨")
root.geometry("1180x760")
root.minsize(1050, 680)
root.configure(bg=C_BG)

# ==========================================
#  CANVAS GRAPHICS ENGINE & HELPERS
# ==========================================
def draw_rounded_rect(canvas, x1, y1, x2, y2, radius=18, **kwargs):
    points = [
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)

def draw_icon(canvas, icon_type, x, y, color=C_LILAC):
    if icon_type == "crown":
        canvas.create_polygon([x-14, y+8, x+14, y+8, x+18, y-8, x+7, y-1, x, y-12, x-7, y-1, x-18, y-8], fill=color, outline="")
        canvas.create_oval(x-18, y-12, x-14, y-8, fill=C_LILAC_LIGHT, outline="")
        canvas.create_oval(x+14, y-12, x+18, y-8, fill=C_LILAC_LIGHT, outline="")
        canvas.create_oval(x-2, y-16, x+2, y-12, fill=C_LILAC_LIGHT, outline="")
    elif icon_type == "sparkle":
        canvas.create_polygon([x, y-14, x+4, y-4, x+14, y, x+4, y+4, x, y+14, x-4, y+4, x-14, y, x-4, y-4], fill=color, outline="")
    elif icon_type == "manager":
        canvas.create_oval(x-7, y-12, x+7, y+2, fill=color, outline="")
        canvas.create_arc(x-14, y-2, x+14, y+18, start=0, extent=180, fill=color, outline="")
    elif icon_type == "guest":
        canvas.create_oval(x-6, y-10, x+6, y+2, fill=color, outline="")
        canvas.create_arc(x-12, y+1, x+12, y+17, start=0, extent=180, fill=color, outline="")

def create_glow_button(parent, text, command, style="solid", width=180, height=44, radius=22):
    canvas = tk.Canvas(parent, width=width, height=height, bg=parent["bg"], highlightthickness=0, cursor="hand2")
    fill_c = C_PURPLE if style == "solid" else C_SURFACE
    hov_c  = C_ACCENT if style == "solid" else C_CARD_HOVER
    text_c = C_TEXT if style == "solid" else C_LILAC_LIGHT
    border_c = "" if style == "solid" else C_BORDER
    
    rect = draw_rounded_rect(canvas, 2, 2, width-2, height-2, radius=radius, fill=fill_c, outline=border_c, width=1.5)
    canvas.create_text(width//2, height//2, text=text, font=(FONT_MAIN, 11, "bold"), fill=text_c)

    def on_hover(e):
        canvas.itemconfig(rect, fill=hov_c)
        if style != "solid": canvas.itemconfig(rect, outline=C_LILAC)
    def on_leave(e):
        canvas.itemconfig(rect, fill=fill_c)
        if style != "solid": canvas.itemconfig(rect, outline=border_c)

    canvas.bind("<Enter>", on_hover)
    canvas.bind("<Leave>", on_leave)
    canvas.bind("<Button-1>", lambda e: command())
    return canvas

def create_glass_card(parent, pad_x=25, pad_y=25):
    outer = tk.Frame(parent, bg=C_BORDER, padx=1, pady=1)
    card = tk.Frame(outer, bg=C_CARD, padx=pad_x, pady=pad_y)
    card.pack(fill="both", expand=True)
    return outer, card

def create_input_field(parent, label_text, row, col, default=""):
    lbl = tk.Label(parent, text=label_text.upper(), font=(FONT_MAIN, 8, "bold"), fg=C_MUTED, bg=C_CARD)
    lbl.grid(row=row*2, column=col, sticky="w", pady=(6, 2), padx=8)
    
    frame = tk.Frame(parent, bg=C_BORDER, padx=1, pady=1)
    frame.grid(row=row*2+1, column=col, sticky="ew", pady=(0, 6), padx=8)
    
    entry = tk.Entry(frame, font=(FONT_MAIN, 10), bg=C_SURFACE, fg=C_TEXT, insertbackground=C_LILAC_LIGHT, relief="flat", highlightthickness=0)
    entry.pack(fill="x", ipady=7, padx=8)
    if default:
        entry.insert(0, default)
    return entry

# ==========================================
# 🗂️ MAIN SCREENS SETUP
# ==========================================
container = tk.Frame(root, bg=C_BG)
container.pack(fill="both", expand=True)

role_screen         = tk.Frame(container, bg=C_BG)
customer_home       = tk.Frame(container, bg=C_BG)
availability_screen = tk.Frame(container, bg=C_BG)
booking_screen      = tk.Frame(container, bg=C_BG)
manager_screen      = tk.Frame(container, bg=C_BG)

for s in (role_screen, customer_home, availability_screen, booking_screen, manager_screen):
    s.place(x=0, y=0, relwidth=1, relheight=1)

def show_screen(s):
    s.tkraise()

# ==========================================
# 0️⃣ ROLE SELECTION PORTAL
# ==========================================
portal_center = tk.Frame(role_screen, bg=C_BG)
portal_center.place(relx=0.5, rely=0.5, anchor="center")

hero_cv = tk.Canvas(portal_center, width=120, height=80, bg=C_BG, highlightthickness=0)
hero_cv.pack()
draw_icon(hero_cv, "crown", 60, 45, color=C_LILAC)
draw_icon(hero_cv, "sparkle", 100, 25, color=C_LILAC_LIGHT)

tk.Label(portal_center, text="L U X E S T A Y", font=(FONT_MAIN, 26, "bold"), fg=C_TEXT, bg=C_BG).pack()
tk.Label(portal_center, text="Timeless luxury, modern comfort", font=(FONT_MAIN, 11), fg=C_MUTED, bg=C_BG).pack(pady=(4, 35))

cards_box = tk.Frame(portal_center, bg=C_BG)
cards_box.pack()

def build_portal_card(parent, title, subtitle, icon, cmd):
    outer, card = create_glass_card(parent, pad_x=30, pad_y=25)
    outer.pack(side="left", padx=15)
    
    icv = tk.Canvas(card, width=60, height=45, bg=C_CARD, highlightthickness=0)
    icv.pack()
    draw_icon(icv, icon, 30, 25, color=C_LILAC)
    
    tk.Label(card, text=title, font=(FONT_MAIN, 15, "bold"), fg=C_TEXT, bg=C_CARD).pack(pady=(6, 2))
    tk.Label(card, text=subtitle, font=(FONT_MAIN, 9), fg=C_MUTED, bg=C_CARD).pack(pady=(0, 18))
    create_glow_button(card, "Enter Portal →", cmd, style="solid", width=160, height=38).pack()

build_portal_card(cards_box, "Guest Portal", "Discover & reserve royal chambers", "guest", lambda: show_screen(customer_home))
build_portal_card(cards_box, "Hotel Manager", "Real-time SQL records & inventory", "manager", lambda: [refresh_manager_table(), show_screen(manager_screen)])

# ==========================================
# 1️⃣ CUSTOMER HOMEPAGE
# ==========================================
c_center = tk.Frame(customer_home, bg=C_BG)
c_center.place(relx=0.5, rely=0.5, anchor="center")

outer_ch, ch_card = create_glass_card(c_center, pad_x=45, pad_y=40)
outer_ch.pack()

tk.Label(ch_card, text="GUEST SUITE", font=(FONT_MAIN, 9, "bold"), fg=C_LILAC, bg=C_CARD).pack()
tk.Label(ch_card, text="Welcome to Opulence", font=(FONT_MAIN, 22, "bold"), fg=C_TEXT, bg=C_CARD).pack(pady=(2, 6))
tk.Label(ch_card, text="Experience architectural sanctuaries crafted for serenity.", font=(FONT_MAIN, 10), fg=C_MUTED, bg=C_CARD).pack(pady=(0, 25))

create_glow_button(ch_card, "Explore Available Rooms ✨", lambda: [refresh_availability(), show_screen(availability_screen)], style="solid", width=260, height=46).pack(pady=7)
create_glow_button(ch_card, "Direct Booking Form", lambda: [update_dropdown_options(), show_screen(booking_screen)], style="solid", width=260, height=46).pack(pady=7)
create_glow_button(ch_card, "← Back to Portal", lambda: show_screen(role_screen), style="solid", width=260, height=40).pack(pady=(18, 0))

# ==========================================
# 2️⃣ AVAILABILITY SCREEN (SQL POWERED)
# ==========================================
outer_av, av_card = create_glass_card(availability_screen, pad_x=30, pad_y=25)
outer_av.place(relx=0.5, rely=0.5, anchor="center", width=750)

header_av = tk.Frame(av_card, bg=C_CARD)
header_av.pack(fill="x", pady=(0, 15))
tk.Label(header_av, text="SUITE AVAILABILITY", font=(FONT_MAIN, 9, "bold"), fg=C_LILAC, bg=C_CARD).pack(anchor="w")
tk.Label(header_av, text="Select Your Sanctuary", font=(FONT_MAIN, 18, "bold"), fg=C_TEXT, bg=C_CARD).pack(anchor="w")

rooms_frame = tk.Frame(av_card, bg=C_CARD)
rooms_frame.pack(fill="both", expand=True, pady=10)

def refresh_availability():
    for w in rooms_frame.winfo_children():
        w.destroy()
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT name, type, price, status FROM rooms ORDER BY room_id ASC")
        db_rooms = cursor.fetchall()
        cursor.close()
        conn.close()

        for room in db_rooms:
            row_outer = tk.Frame(rooms_frame, bg=C_BORDER, padx=1, pady=1)
            row_outer.pack(fill="x", pady=4)
            row = tk.Frame(row_outer, bg=C_SURFACE, padx=14, pady=10)
            row.pack(fill="x")
            
            info_col = tk.Frame(row, bg=C_SURFACE)
            info_col.pack(side="left")
            tk.Label(info_col, text=room["name"], font=(FONT_MAIN, 11, "bold"), fg=C_TEXT, bg=C_SURFACE).pack(anchor="w")
            tk.Label(info_col, text=f"{room['type']}  •  {room['price']}", font=(FONT_MAIN, 9), fg=C_MUTED, bg=C_SURFACE).pack(anchor="w")
            
            is_avail = (room["status"] == "Available")
            badge_bg = C_AVAIL_BG if is_avail else C_BOOKED_BG
            badge_fg = C_AVAIL_FG if is_avail else C_BOOKED_FG
            badge_txt = "● AVAILABLE" if is_avail else "■ RESERVED"
            
            badge = tk.Label(row, text=badge_txt, font=(FONT_MAIN, 8, "bold"), fg=badge_fg, bg=badge_bg, padx=10, pady=4)
            badge.pack(side="right")
    except Error as e:
        messagebox.showerror("SQL Error", f"Could not load rooms:\n{e}")

av_nav = tk.Frame(av_card, bg=C_CARD)
av_nav.pack(fill="x", pady=(15, 0))
create_glow_button(av_nav, "Proceed to Reservation →", lambda: [update_dropdown_options(), show_screen(booking_screen)], style="solid", width=220, height=42).pack(side="right")
create_glow_button(av_nav, "← Back", lambda: show_screen(customer_home), style="solid", width=120, height=42).pack(side="left")

# ==========================================
# 3️⃣ BOOKING SCREEN (SQL TRANSACTIONS)
# ==========================================
outer_bk, bk_card = create_glass_card(booking_screen, pad_x=35, pad_y=25)
outer_bk.place(relx=0.5, rely=0.5, anchor="center", width=700)

tk.Label(bk_card, text="NEW RESERVATION", font=(FONT_MAIN, 9, "bold"), fg=C_LILAC, bg=C_CARD).pack(anchor="w")
tk.Label(bk_card, text="Book Your Stay", font=(FONT_MAIN, 18, "bold"), fg=C_TEXT, bg=C_CARD).pack(anchor="w", pady=(0, 15))

form_grid = tk.Frame(bk_card, bg=C_CARD)
form_grid.pack(fill="x")
form_grid.columnconfigure(0, weight=1)
form_grid.columnconfigure(1, weight=1)

# Suite Dropdown
tk.Label(form_grid, text="DESIRED SUITE", font=(FONT_MAIN, 8, "bold"), fg=C_MUTED, bg=C_CARD).grid(row=0, column=0, sticky="w", padx=8, pady=(4, 2))
drp_frame = tk.Frame(form_grid, bg=C_BORDER, padx=1, pady=1)
drp_frame.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 6))

room_var = tk.StringVar()
room_dropdown = tk.OptionMenu(drp_frame, room_var, "")
room_dropdown.config(bg=C_SURFACE, fg=C_TEXT, activebackground=C_PURPLE, activeforeground=C_TEXT, relief="flat", highlightthickness=0, font=(FONT_MAIN, 9))
room_dropdown["menu"].config(bg=C_SURFACE, fg=C_TEXT, font=(FONT_MAIN, 9))
room_dropdown.pack(fill="x", ipady=4)

def update_dropdown_options():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM rooms ORDER BY room_id ASC")
        names = [r[0] for r in cursor.fetchall()]
        cursor.close()
        conn.close()

        menu = room_dropdown["menu"]
        menu.delete(0, "end")
        for name in names:
            menu.add_command(label=name, command=lambda val=name: room_var.set(val))
        if names:
            if room_var.get() not in names:
                room_var.set(names[0])
    except Error as e:
        print("Dropdown load error:", e)

in_name     = create_input_field(form_grid, "Full Name", 0, 1)
in_phone    = create_input_field(form_grid, "Contact Number", 1, 0)
in_guests   = create_input_field(form_grid, "Number of Guests", 1, 1, default="2 Guests")
in_checkin  = create_input_field(form_grid, "Check-in Date (YYYY-MM-DD)", 2, 0, default="2026-09-01")
in_checkout = create_input_field(form_grid, "Check-out Date (YYYY-MM-DD)", 2, 1, default="2026-09-05")

def submit_booking():
    name = in_name.get().strip()
    phone = in_phone.get().strip()
    cin = in_checkin.get().strip()
    cout = in_checkout.get().strip()
    guests = in_guests.get().strip()
    sel_room = room_var.get()

    if not name or not phone or cin in ("", "YYYY-MM-DD") or cout in ("", "YYYY-MM-DD"):
        messagebox.showwarning("Incomplete Details", "Please fill in all requested fields.")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # 1. Verify availability in DB
        cursor.execute("SELECT status FROM rooms WHERE name = %s", (sel_room,))
        row = cursor.fetchone()
        if not row or row["status"] == "Booked":
            messagebox.showerror("Suite Unavailable", f"'{sel_room}' is currently booked in the database! Please select another.")
            cursor.close()
            conn.close()
            return

        new_id = f"BK-{random.randint(1000, 9999)}"

        # 2. Insert booking record
        cursor.execute("""
            INSERT INTO bookings (booking_id, room_name, guest_name, phone, checkin, checkout, guests)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (new_id, sel_room, name, phone, cin, cout, guests))

        # 3. Update room status to Booked
        cursor.execute("UPDATE rooms SET status = 'Booked' WHERE name = %s", (sel_room,))
        
        conn.commit()
        cursor.close()
        conn.close()

        refresh_availability()
        messagebox.showinfo("Reservation Confirmed ✨", f"Booking ID: {new_id}\nSuite: {sel_room}\nGuest: {name}\n")
        
        in_name.delete(0, "end")
        in_phone.delete(0, "end")
        show_screen(availability_screen)
    except Error as e:
        messagebox.showerror("SQL Transaction Failed", f"Could not complete booking:\n{e}")

bk_actions = tk.Frame(bk_card, bg=C_CARD)
bk_actions.pack(fill="x", pady=(20, 0))
create_glow_button(bk_actions, "Confirm Reservation ✨", submit_booking, style="solid", width=200, height=42).pack(side="right")
create_glow_button(bk_actions, "← Back", lambda: show_screen(availability_screen), style="outline", width=120, height=42).pack(side="left")

# ==========================================
# 4️⃣ HOTEL MANAGER DASHBOARD (LIVE SQL QUERIES)
# ==========================================
mgr_wrap = tk.Frame(manager_screen, bg=C_BG, padx=25, pady=20)
mgr_wrap.pack(fill="both", expand=True)

# Top Bar
mgr_top = tk.Frame(mgr_wrap, bg=C_BG)
mgr_top.pack(fill="x", pady=(0, 15))

title_col = tk.Frame(mgr_top, bg=C_BG)
title_col.pack(side="left")
tk.Label(title_col, text="MANAGEMENT INTELLIGENCE", font=(FONT_MAIN, 17, "bold"), fg=C_LILAC, bg=C_BG).pack(anchor="w")

top_btns = tk.Frame(mgr_top, bg=C_BG)
top_btns.pack(side="right")

# --- POPUP: ADD ROOM WINDOW (INSERT INTO SQL) ---
def open_add_room_modal():
    modal = tk.Toplevel(root)
    modal.title("Add New Suite")
    modal.geometry("450x420")
    modal.configure(bg=C_BG)
    modal.grab_set()

    modal_outer, modal_card = create_glass_card(modal, pad_x=25, pad_y=20)
    modal_outer.pack(fill="both", expand=True, padx=20, pady=20)

    tk.Label(modal_card, text="HOTEL INVENTORY", font=(FONT_MAIN, 8, "bold"), fg=C_LILAC, bg=C_CARD).pack(anchor="w")
    tk.Label(modal_card, text="Register New Suite", font=(FONT_MAIN, 16, "bold"), fg=C_TEXT, bg=C_CARD).pack(anchor="w", pady=(0, 15))

    m_form = tk.Frame(modal_card, bg=C_CARD)
    m_form.pack(fill="x")
    m_form.columnconfigure(0, weight=1)

    r_name_in  = create_input_field(m_form, "Suite / Room Name", 0, 0, default="Lotus Garden Villa")
    r_type_in  = create_input_field(m_form, "Category / Type", 1, 0, default="Deluxe King")
    r_price_in = create_input_field(m_form, "Tariff (Price / Night)", 2, 0, default="₹14,000/n")

    def save_new_room_to_mysql():
        name = r_name_in.get().strip()
        rtype = r_type_in.get().strip()
        price = r_price_in.get().strip()

        if not name or not rtype or not price:
            messagebox.showwarning("Incomplete", "Please complete all room details.", parent=modal)
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO rooms (name, type, price, status) VALUES (%s, %s, %s, 'Available')", (name, rtype, price))
            conn.commit()
            cursor.close()
            conn.close()

            update_dropdown_options()
            refresh_availability()
            update_metrics()
            messagebox.showinfo("Success", f"Suite '{name}' added successfully!", parent=modal)
            modal.destroy()
        except mysql.connector.IntegrityError:
            messagebox.showerror("Duplicate Suite", "A room with this name already exists in Hotel", parent=modal)
        except Error as e:
            messagebox.showerror("SQL Error", f"Failed to add suite:\n{e}", parent=modal)

    m_actions = tk.Frame(modal_card, bg=C_CARD)
    m_actions.pack(fill="x", pady=(18, 0))
    create_glow_button(m_actions, "Add Suite ✨", save_new_room_to_mysql, style="solid", width=140, height=38).pack(side="right")
    create_glow_button(m_actions, "Cancel", modal.destroy, style="solid", width=100, height=38).pack(side="left")

create_glow_button(top_btns, "+ Add Suite ✨", open_add_room_modal, style="solid", width=140, height=36, radius=18).pack(side="left", padx=(0, 8))
create_glow_button(top_btns, "Exit Dashboard 🚪", lambda: show_screen(role_screen), style="solid", width=140, height=36, radius=18).pack(side="left")

# Metric Cards
stat_bar = tk.Frame(mgr_wrap, bg=C_BG)
stat_bar.pack(fill="x", pady=(0, 14))

def make_stat_tile(parent, title, var_ref, color):
    outer, card = create_glass_card(parent, pad_x=18, pad_y=10)
    outer.pack(side="left", fill="x", expand=True, padx=4)
    tk.Label(card, text=title.upper(), font=(FONT_MAIN, 8, "bold"), fg=C_MUTED, bg=C_CARD).pack(anchor="w")
    lbl = tk.Label(card, textvariable=var_ref, font=(FONT_MAIN, 16, "bold"), fg=color, bg=C_CARD)
    lbl.pack(anchor="w")

stat_total_rooms = tk.StringVar()
stat_booked_rooms = tk.StringVar()
stat_revenue = tk.StringVar()

make_stat_tile(stat_bar, "Total Suites", stat_total_rooms, C_TEXT)
make_stat_tile(stat_bar, "Occupancy Status", stat_booked_rooms, "#1733FF")
make_stat_tile(stat_bar, "Estimated Revenue", stat_revenue,"#1733FF")

def update_metrics():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM rooms")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM rooms WHERE status = 'Booked'")
        booked = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()

        stat_total_rooms.set(f"{total} Suites")
        stat_booked_rooms.set(f"{booked} / {total} Active")
        stat_revenue.set(f"₹{booked * 12500:,}")
    except Error as e:
        print("Metrics error:", e)

# Controls Bar
controls_outer, controls_card = create_glass_card(mgr_wrap, pad_x=15, pad_y=10)
controls_outer.pack(fill="x", pady=(0, 12))

tk.Label(controls_card, text="🔍", font=(FONT_MAIN, 12), fg=C_LILAC, bg=C_CARD).pack(side="left", padx=(0, 4))
search_var = tk.StringVar()
search_frame = tk.Frame(controls_card, bg=C_BORDER, padx=1, pady=1)
search_frame.pack(side="left", padx=(0, 20))
search_entry = tk.Entry(search_frame, textvariable=search_var, font=(FONT_MAIN, 9), bg=C_SURFACE, fg=C_TEXT, insertbackground=C_LILAC, relief="flat", width=24)
search_entry.pack(ipady=5, padx=6)
search_var.trace_add("write", lambda *args: filter_bookings())

tk.Label(controls_card, text="Sort By:", font=(FONT_MAIN, 9, "bold"), fg="#FF0000", bg=C_CARD).pack(side="left", padx=(0, 6))
sort_field_var = tk.StringVar(value="Name")
sort_dropdown = tk.OptionMenu(controls_card, sort_field_var, "Name", "Date (Check-in)", "Booking ID", command=lambda _: filter_bookings())
sort_dropdown.config(bg=C_SURFACE, fg=C_TEXT, relief="flat", highlightthickness=0, font=(FONT_MAIN, 9))
sort_dropdown["menu"].config(bg=C_SURFACE, fg=C_TEXT)
sort_dropdown.pack(side="left", padx=(0, 10))

sort_order_var = tk.StringVar(value="Ascending")
order_dropdown = tk.OptionMenu(controls_card, sort_order_var, "Ascending", "Descending", command=lambda _: filter_bookings())
order_dropdown.config(bg=C_SURFACE, fg=C_TEXT, relief="flat", highlightthickness=0, font=(FONT_MAIN, 9))
order_dropdown["menu"].config(bg=C_SURFACE, fg=C_TEXT)
order_dropdown.pack(side="left")

# --- Treeview Table Styling ---
style = ttk.Style()
style.theme_use("default")
style.configure(
    "Custom.Treeview",
    background=C_CARD,
    foreground=C_TEXT,
    fieldbackground=C_CARD,
    rowheight=34,
    font=(FONT_MAIN, 12),
    borderwidth=0
)
style.configure(
    "Custom.Treeview.Heading",
    background=C_SURFACE,
    foreground="#F8A602",
    font=(FONT_MAIN, 12, "bold"),
    relief="flat",
    padding=6
)
style.map("Custom.Treeview", background=[("selected", C_PURPLE)], foreground=[("selected", C_TEXT)])

table_outer = tk.Frame(mgr_wrap, bg=C_BORDER, padx=1, pady=1)
table_outer.pack(fill="both", expand=True)

columns = ("id", "room", "name", "phone", "checkin", "checkout", "guests")
tree = ttk.Treeview(table_outer, columns=columns, show="headings", selectmode="browse", style="Custom.Treeview")

tree.heading("id", text="BOOKING ID")
tree.heading("room", text="RESERVED SUITE")
tree.heading("name", text="PRIMARY GUEST")
tree.heading("phone", text="PHONE")
tree.heading("checkin", text="CHECK-IN")
tree.heading("checkout", text="CHECK-OUT")
tree.heading("guests", text="PARTY SIZE")

tree.column("id", width=110, anchor="center")
tree.column("room", width=220, anchor="w")
tree.column("name", width=180, anchor="w")
tree.column("phone", width=140, anchor="center")
tree.column("checkin", width=110, anchor="center")
tree.column("checkout", width=110, anchor="center")
tree.column("guests", width=100, anchor="center")

tree_scroll = ttk.Scrollbar(table_outer, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=tree_scroll.set)
tree.pack(side="left", fill="both", expand=True)
tree_scroll.pack(side="right", fill="y")

# Fetch and filter with MySQL
def refresh_manager_table(data_list=None):
    for r in tree.get_children():
        tree.delete(r)

    if data_list is not None:
        for b in data_list:
            tree.insert("", "end", values=(b["booking_id"], b["room_name"], b["guest_name"], b["phone"], str(b["checkin"]), str(b["checkout"]), b["guests"]))
    else:
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM bookings ORDER BY checkin ASC")
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            for b in rows:
                tree.insert("", "end", values=(b["booking_id"], b["room_name"], b["guest_name"], b["phone"], str(b["checkin"]), str(b["checkout"]), b["guests"]))
        except Error as e:
            print("Table query error:", e)

    update_metrics()

def filter_bookings():
    q = f"%{search_var.get().strip().lower()}%"
    key_map = {"Name": "guest_name", "Date (Check-in)": "checkin", "Booking ID": "booking_id"}
    sort_column = key_map.get(sort_field_var.get(), "guest_name")
    order_dir = "DESC" if sort_order_var.get() == "Descending" else "ASC"

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = f"""
            SELECT * FROM bookings 
            WHERE LOWER(guest_name) LIKE %s 
               OR LOWER(room_name) LIKE %s 
               OR LOWER(booking_id) LIKE %s 
               OR phone LIKE %s
            ORDER BY {sort_column} {order_dir}
        """
        cursor.execute(query, (q, q, q, q))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        refresh_manager_table(rows)
    except Error as e:
        print("Filter error:", e)

def delete_booking():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Selection Required", "Please select a booking from the table to cancel.")
        return

    vals = tree.item(selected, "values")
    b_id, r_name, g_name = vals[0], vals[1], vals[2]

    if messagebox.askyesno("Cancel Booking", f"Revoke booking {b_id} for guest '{g_name}' in MySQL?\n\nThis will reset '{r_name}' to Available."):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            # 1. Delete booking
            cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (b_id,))
            # 2. Revert room status
            cursor.execute("UPDATE rooms SET status = 'Available' WHERE name = %s", (r_name,))
            conn.commit()
            cursor.close()
            conn.close()

            refresh_availability()
            filter_bookings()
            messagebox.showinfo("Cancelled", f"Booking {b_id} removed from databases.")
        except Error as e:
            messagebox.showerror("SQL Error", f"Failed to cancel booking:\n{e}")

# ====================================================
# ✏️ POPUP: EDIT STORED INFORMATION (UPDATE SQL QUERY)
# ====================================================
def open_edit_booking_modal():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Selection Required", "Please select a booking record from the table to edit.")
        return

    vals = tree.item(selected, "values")
    b_id, current_room, current_guest, current_phone, current_cin, current_cout, current_party = vals

    modal = tk.Toplevel(root)
    modal.title(f"Edit Booking {b_id}")
    modal.geometry("560x520")
    modal.configure(bg=C_BG)
    modal.grab_set()

    modal_outer, modal_card = create_glass_card(modal, pad_x=30, pad_y=25)
    modal_outer.pack(fill="both", expand=True, padx=20, pady=20)

    tk.Label(modal_card, text=f"MODIFY RECORD • {b_id}", font=(FONT_MAIN, 9, "bold"), fg=C_LILAC, bg=C_CARD).pack(anchor="w")
    tk.Label(modal_card, text="Update Guest & Stay Details", font=(FONT_MAIN, 16, "bold"), fg=C_TEXT, bg=C_CARD).pack(anchor="w", pady=(2, 14))

    e_form = tk.Frame(modal_card, bg=C_CARD)
    e_form.pack(fill="x")
    e_form.columnconfigure(0, weight=1)
    e_form.columnconfigure(1, weight=1)

    # Suite dropdown (only shows available rooms + the currently assigned room)
    tk.Label(e_form, text="ASSIGNED SUITE", font=(FONT_MAIN, 8, "bold"), fg=C_MUTED, bg=C_CARD).grid(row=0, column=0, sticky="w", padx=8, pady=(4, 2))
    e_drp_frame = tk.Frame(e_form, bg=C_BORDER, padx=1, pady=1)
    e_drp_frame.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 6))

    edit_room_var = tk.StringVar(value=current_room)
    edit_room_menu = tk.OptionMenu(e_drp_frame, edit_room_var, current_room)
    edit_room_menu.config(bg=C_SURFACE, fg=C_TEXT, relief="flat", highlightthickness=0, font=(FONT_MAIN, 9))
    edit_room_menu["menu"].config(bg=C_SURFACE, fg=C_TEXT)
    edit_room_menu.pack(fill="x", ipady=4)

    # Populate dropdown choices safely
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM rooms WHERE status = 'Available' OR name = %s ORDER BY name ASC", (current_room,))
        suite_options = [r[0] for r in cursor.fetchall()]
        cursor.close()
        conn.close()

        menu_obj = edit_room_menu["menu"]
        menu_obj.delete(0, "end")
        for s_opt in suite_options:
            menu_obj.add_command(label=s_opt, command=lambda val=s_opt: edit_room_var.set(val))
    except Error as e:
        print("Suite options load error:", e)

    # Input fields
    e_name_in     = create_input_field(e_form, "Primary Guest Name", 0, 1, default=current_guest)
    e_phone_in    = create_input_field(e_form, "Contact Phone", 1, 0, default=current_phone)
    e_guests_in   = create_input_field(e_form, "Number of Guests", 1, 1, default=current_party)
    e_checkin_in  = create_input_field(e_form, "Check-in Date (YYYY-MM-DD)", 2, 0, default=current_cin)
    e_checkout_in = create_input_field(e_form, "Check-out Date (YYYY-MM-DD)", 2, 1, default=current_cout)

    def save_booking_updates():
        new_room  = edit_room_var.get().strip()
        new_name  = e_name_in.get().strip()
        new_phone = e_phone_in.get().strip()
        new_party = e_guests_in.get().strip()
        new_cin   = e_checkin_in.get().strip()
        new_cout  = e_checkout_in.get().strip()

        if not new_name or not new_phone or not new_cin or not new_cout:
            messagebox.showwarning("Incomplete", "All booking fields must be filled.", parent=modal)
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            # If room was changed, handle status update for both old and new suites
            if new_room != current_room:
                # Check if newly chosen room is still available
                cursor.execute("SELECT status FROM rooms WHERE name = %s", (new_room,))
                row = cursor.fetchone()
                if not row or row[0] == "Booked":
                    messagebox.showerror("Room Unavailable", f"'{new_room}' is no longer available. Please select another.", parent=modal)
                    cursor.close()
                    conn.close()
                    return

                # Free old room and reserve new room
                cursor.execute("UPDATE rooms SET status = 'Available' WHERE name = %s", (current_room,))
                cursor.execute("UPDATE rooms SET status = 'Booked' WHERE name = %s", (new_room,))

            # Update booking table record
            cursor.execute("""
                UPDATE bookings 
                SET room_name = %s, guest_name = %s, phone = %s, guests = %s, checkin = %s, checkout = %s
                WHERE booking_id = %s
            """, (new_room, new_name, new_phone, new_party, new_cin, new_cout, b_id))

            conn.commit()
            cursor.close()
            conn.close()

            refresh_availability()
            filter_bookings()
            messagebox.showinfo("Updated ✨", f"Details for booking {b_id} have been updated successfully!", parent=modal)
            modal.destroy()
        except Error as e:
            messagebox.showerror("SQL Update Error", f"Failed to update booking:\n{e}", parent=modal)

    e_actions = tk.Frame(modal_card, bg=C_CARD)
    e_actions.pack(fill="x", pady=(20, 0))
    create_glow_button(e_actions, "Save Changes ✨", save_booking_updates, style="solid", width=160, height=40).pack(side="right")
    create_glow_button(e_actions, "Cancel", modal.destroy, style="outline", width=110, height=40).pack(side="left")

# Bottom Action Toolbar
action_bar = tk.Frame(mgr_wrap, bg=C_BG, pady=10)
action_bar.pack(fill="x")
create_glow_button(action_bar, "🗑️  Cancel Selected Booking", delete_booking, style="solid", width=220, height=40).pack(side="right", padx=(10, 0))
create_glow_button(action_bar, "✏️  Edit Selected Booking", open_edit_booking_modal, style="solid", width=200, height=40).pack(side="right")

# --- App Launch ---
update_dropdown_options()
refresh_availability()
update_metrics()
show_screen(role_screen)

root.mainloop()