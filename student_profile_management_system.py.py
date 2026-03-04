# ================= IMPORTS =================
import os
import shutil
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from datetime import datetime

# ================= DATABASE =================

def connection():
    return sqlite3.connect("spms_db.sqlite")

def create_table():
    conn = connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_image TEXT,
            stud_id TEXT UNIQUE,
            fname TEXT,
            lname TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            date_update TEXT
        )
    """)
    conn.commit()
    conn.close()

create_table()

# ================= MAIN WINDOW =================

root = tk.Tk()
root.title("Student Profile Management System")
root.geometry("900x600")

# ================= TREEVIEW =================

columns = ("stud_id", "fname", "lname", "phone", "email")

tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col.upper())
    tree.column(col, width=120)

tree.pack(pady=10, fill="x")

# ================= IMAGE DISPLAY =================

image_frame = tk.Frame(root)
image_frame.pack(pady=10)

profile_label = tk.Label(image_frame, text="Student Image", font=("Arial", 12))
profile_label.pack()

profile_image_label = tk.Label(image_frame)
profile_image_label.pack()

# ================= FUNCTIONS =================

def refresh_tree():
    for row in tree.get_children():
        tree.delete(row)

    conn = connection()
    cursor = conn.cursor()
    cursor.execute("SELECT stud_id, fname, lname, phone, email FROM students")
    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", "end", values=row)

def browse_image():
    filepath = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )
    if filepath:
        image_path_var.set(filepath)

def save_student():
    studid = stud_id_var.get()
    fname = fname_var.get()
    lname = lname_var.get()
    phone = phone_var.get()
    email = email_var.get()
    address = address_var.get()
    image_path = image_path_var.get()

    if not studid or not fname:
        messagebox.showerror("Error", "Student ID and First Name required!")
        return

    if not os.path.exists("uploaded"):
        os.makedirs("uploaded")

    image_filename = ""
    if image_path:
        image_filename = os.path.basename(image_path)
        destination = os.path.join("uploaded", image_filename)
        shutil.copy(image_path, destination)

    try:
        conn = connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students 
            (profile_image, stud_id, fname, lname, phone, email, address, date_update)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            image_filename,
            studid,
            fname,
            lname,
            phone,
            email,
            address,
            datetime.now().strftime("%Y-%m-%d")
        ))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Student saved successfully!")
        refresh_tree()
        clear_fields()

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Student ID already exists!")

def delete_student():
    selected = tree.selection()
    if not selected:
        return

    stud_id = tree.item(selected[0])["values"][0]

    conn = connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE stud_id=?", (stud_id,))
    conn.commit()
    conn.close()

    refresh_tree()
    profile_image_label.config(image="")

def show_selected_image(event=None):
    selected = tree.selection()
    if not selected:
        return

    stud_id = tree.item(selected[0])["values"][0]

    conn = connection()
    cursor = conn.cursor()
    cursor.execute("SELECT profile_image FROM students WHERE stud_id=?", (stud_id,))
    result = cursor.fetchone()
    conn.close()

    if result and result[0]:
        image_path = os.path.join("uploaded", result[0])
        if os.path.exists(image_path):
            img = Image.open(image_path)
            img = img.resize((150,150))
            photo = ImageTk.PhotoImage(img)
            profile_image_label.config(image=photo)
            profile_image_label.image = photo
        else:
            profile_image_label.config(image="")

def clear_fields():
    stud_id_var.set("")
    fname_var.set("")
    lname_var.set("")
    phone_var.set("")
    email_var.set("")
    address_var.set("")
    image_path_var.set("")

# ================= FORM =================

form_frame = tk.Frame(root)
form_frame.pack(pady=10)

stud_id_var = tk.StringVar()
fname_var = tk.StringVar()
lname_var = tk.StringVar()
phone_var = tk.StringVar()
email_var = tk.StringVar()
address_var = tk.StringVar()
image_path_var = tk.StringVar()

tk.Label(form_frame, text="Student ID").grid(row=0, column=0)
tk.Entry(form_frame, textvariable=stud_id_var).grid(row=0, column=1)

tk.Label(form_frame, text="First Name").grid(row=1, column=0)
tk.Entry(form_frame, textvariable=fname_var).grid(row=1, column=1)

tk.Label(form_frame, text="Last Name").grid(row=2, column=0)
tk.Entry(form_frame, textvariable=lname_var).grid(row=2, column=1)

tk.Label(form_frame, text="Phone").grid(row=3, column=0)
tk.Entry(form_frame, textvariable=phone_var).grid(row=3, column=1)

tk.Label(form_frame, text="Email").grid(row=4, column=0)
tk.Entry(form_frame, textvariable=email_var).grid(row=4, column=1)

tk.Label(form_frame, text="Address").grid(row=5, column=0)
tk.Entry(form_frame, textvariable=address_var).grid(row=5, column=1)

tk.Label(form_frame, text="Image").grid(row=6, column=0)
tk.Entry(form_frame, textvariable=image_path_var, width=25).grid(row=6, column=1)
tk.Button(form_frame, text="Browse", command=browse_image).grid(row=6, column=2)

# ================= BUTTONS =================

button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(button_frame, text="Save", width=12, command=save_student).grid(row=0, column=0, padx=5)
tk.Button(button_frame, text="Delete", width=12, command=delete_student).grid(row=0, column=1, padx=5)
tk.Button(button_frame, text="Clear", width=12, command=clear_fields).grid(row=0, column=2, padx=5)

tree.bind("<<TreeviewSelect>>", show_selected_image)

refresh_tree()

root.mainloop()