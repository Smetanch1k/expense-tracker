import requests
from tkinter import *
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from tkinter import simpledialog

# Сервер мекенжайын енгізу
server_url = simpledialog.askstring("Сервер", "Сервердің (ngrok) URL мекенжайын енгізіңіз")
if not server_url:
    messagebox.showerror("Қате", "Сервердің URL мекенжайы енгізілмеген!")
    exit()


# Функциялар

def fetch_data():
    try:
        response = requests.get(f"{server_url}/transactions")
        if response.status_code == 200:
            transactions = response.json()
            treeview.delete(*treeview.get_children())
            for transaction in transactions:
                treeview.insert("", END, values=(
                transaction["id"], transaction["date"], transaction["type"], transaction["amount"],
                transaction["comment"]))
            update_summary()
        else:
            messagebox.showerror("Қате", "Серверден деректерді алу мүмкін болмады")
    except Exception as e:
        messagebox.showerror("Қате", f"Серверге қосылу қатесі: {e}")


def add_transaction():
    # Таңдалған түрді сервердің түсінуіне сәйкес өзгерту
    type_value = type_combobox.get()
    if type_value == "Табыс":
        type_value_server = "Доход"
    elif type_value == "Шығын":
        type_value_server = "Расход"
    else:
        type_value_server = type_value

    data = {
        "date": date_entry.get(),
        "type": type_value_server,
        "amount": amount_entry.get(),
        "comment": comment_entry.get()
    }
    response = requests.post(f"{server_url}/transaction", json=data)
    if response.status_code == 200:
        fetch_data()


def delete_transaction():
    selected_item = treeview.selection()
    if selected_item:
        transaction_id = treeview.item(selected_item, "values")[0]
        requests.delete(f"{server_url}/transaction/{transaction_id}")
        fetch_data()


def update_summary():
    try:
        response = requests.get(f"{server_url}/summary")
        if response.status_code == 200:
            summary = response.json()
            income_label.config(text=f"Табыс: {summary.get('Доход', 0)} ₸")
            expense_label.config(text=f"Шығын: {summary.get('Расход', 0)} ₸")
            balance_label.config(text=f"Қалдық: {summary.get('Баланс', 0)} ₸")
        else:
            messagebox.showerror("Қате", "Серверден қорытынды деректерді алу мүмкін болмады")
    except Exception as e:
        messagebox.showerror("Қате", f"Қорытындыны жаңарту қатесі: {e}")


# Интерфейс Tkinter
root = Tk()
root.title("Үй бухгалтериясы")
root.geometry("700x400")

left_frame = Frame(root, bd=2, relief=SUNKEN)
left_frame.pack(side=LEFT, pady=10)

date_label = Label(left_frame, text="Күн:")
date_label.pack(anchor="w", pady=5)
date_entry = DateEntry(left_frame, width=12, date_pattern="dd.mm.yyyy")
date_entry.pack(anchor="w")

type_label = Label(left_frame, text="Түрі:")
type_label.pack(anchor="w", pady=5)
type_combobox = ttk.Combobox(left_frame, values=["Табыс", "Шығын"], state="readonly")
type_combobox.pack(anchor="w")

amount_label = Label(left_frame, text="Сомасы:")
amount_label.pack(anchor="w", pady=5)
amount_entry = Entry(left_frame)
amount_entry.pack(anchor="w")

comment_label = Label(left_frame, text="Түсініктеме:")
comment_label.pack(anchor="w", pady=5)
comment_entry = Entry(left_frame)
comment_entry.pack(anchor="w")

add_button = Button(left_frame, text="Қосу", command=add_transaction)
add_button.pack(anchor="w", pady=5)

delete_button = Button(left_frame, text="Жою", command=delete_transaction)
delete_button.pack(anchor="w", pady=5)

refresh_button = Button(left_frame, text="Жаңарту", command=fetch_data)
refresh_button.pack(anchor="w", pady=5)

right_frame = Frame(root)
right_frame.pack(side=LEFT, fill=BOTH, expand=True)

data_frame = Frame(right_frame, bd=2, relief=SUNKEN)
data_frame.pack(fill=BOTH, expand=True)

treeview = ttk.Treeview(data_frame, columns=("id", "date", "type", "amount", "comment"), show="headings")
treeview.pack(side=LEFT, fill=BOTH, expand=True)

for col in ("id", "date", "type", "amount", "comment"):
    treeview.heading(col, text=col.capitalize())

treeview.column("id", width=30)
treeview.column("date", width=100)
treeview.column("type", width=100)
treeview.column("amount", width=100)
treeview.column("comment", width=200)

scrollbar = ttk.Scrollbar(data_frame, orient="vertical", command=treeview.yview)
scrollbar.pack(side=RIGHT, fill=Y)
treeview.configure(yscrollcommand=scrollbar.set)

summary_frame = Frame(root, pady=10)
summary_frame.pack(side=BOTTOM, fill=X)

income_label = Label(summary_frame, text="Табыс: 0 ₸", font=("Arial", 12))
income_label.pack(side=LEFT, padx=20)

expense_label = Label(summary_frame, text="Шығын: 0 ₸", font=("Arial", 12))
expense_label.pack(side=LEFT, padx=20)

balance_label = Label(summary_frame, text="Қалдық: 0 ₸", font=("Arial", 12, "bold"))
balance_label.pack(side=LEFT, padx=20)

fetch_data()
root.mainloop()
