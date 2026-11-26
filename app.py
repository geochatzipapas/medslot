"""
ΔΙΑΧΕΙΡΙΣΗ ΡΑΝΤΕΒΟΥ ΙΑΤΡΕΙΟΥ
"""

import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# ==============================
# MODEL
# ==============================
# Το Model είναι υπεύθυνο για:
# - τη σύνδεση με τη βάση δεδομένων
# - την ανάκτηση δεδομένων
# - τις CRUD λειτουργίες (Create, Read, Update, Delete)

class ClinicDB:
    def __init__(self):
        self.config = {
            'host': 'localhost',
            'user': 'root', 
            'password': 'root',
            'database': 'clinic_db'
        }

    def connect(self):
        try:
            return mysql.connector.connect(**self.config)
        except:
            # Αυτό είναι λογική εμφάνισης μηνύματος, άρα δεν είναι "καθαρό" Model,
            # αλλά στον παρόντα κώδικα βρίσκεται μέσα στο Model.
            messagebox.showerror("Σφάλμα ΒΔ", "Έλεγξε σύνδεση MySQL")
            return None

    def get_appointments(self):
        conn = self.connect()
        if not conn: return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM appointments ORDER BY date, time")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    def add_appointment(self, date, time, patient, reason):
        conn = self.connect()
        if not conn: return False
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO appointments (date, time, patient_name, reason) VALUES (%s,%s,%s,%s)", 
            (date, time, patient, reason)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def update_appointment(self, id, date, time, patient, reason):
        conn = self.connect()
        if not conn: return False
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE appointments SET date=%s,time=%s,patient_name=%s,reason=%s WHERE id=%s", 
            (date,time,patient,reason,id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def delete_appointment(self, id):
        conn = self.connect()
        if not conn: return False
        cursor = conn.cursor()
        cursor.execute("DELETE FROM appointments WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True


# ==============================
# VIEW
# ==============================
# Το View είναι υπεύθυνο για:
# - το παράθυρο εισαγωγής / επεξεργασίας
# - τα labels, entries, textbox, buttons
# - τη συλλογή input από τον χρήστη
#
# Εδώ το AppointmentDialog είναι κυρίως View,
# αλλά περιέχει και λίγη controller λογική μέσα στη save().

class AppointmentDialog:
    def __init__(self, parent, title, callback, appt=None):
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("450x400")
        self.window.resizable(False, False)

        self.callback = callback

        # VIEW: πεδίο ημερομηνίας
        tk.Label(self.window, text="Ημερομηνία (2026-04-01):", font=("Arial", 10)).pack(pady=10)
        self.date_entry = tk.Entry(self.window, width=25, font=("Arial", 10))
        self.date_entry.pack(pady=5)
        self.date_entry.insert(0, appt['date'] if appt else "2026-04-01")

        # VIEW: πεδίο ώρας
        tk.Label(self.window, text="Ώρα (09:00):", font=("Arial", 10)).pack(pady=10)
        self.time_entry = tk.Entry(self.window, width=25, font=("Arial", 10))
        self.time_entry.pack(pady=5)
        self.time_entry.insert(0, appt['time'] if appt else "09:00")

        # VIEW: πεδίο ασθενή
        tk.Label(self.window, text="Όνομα Ασθενούς:", font=("Arial", 10)).pack(pady=10)
        self.patient_entry = tk.Entry(self.window, width=30, font=("Arial", 10))
        self.patient_entry.pack(pady=5)
        self.patient_entry.insert(0, appt['patient_name'] if appt else "")

        # VIEW: textbox λόγου επίσκεψης
        tk.Label(self.window, text="Λόγος Επίσκεψης:", font=("Arial", 10)).pack(pady=(20,5))
        self.reason_text = tk.Text(self.window, height=6, width=40, font=("Arial", 10))
        self.reason_text.pack(pady=5, padx=20)
        if appt:
            self.reason_text.insert("1.0", appt['reason'])

        # VIEW: κουμπιά dialog
        btn_frame = tk.Frame(self.window)
        btn_frame.pack(pady=30)

        tk.Button(
            btn_frame,
            text="✅ ΑΠΟΘΗΚΕΥΣΗ",
            command=self.save,
            bg="lightgreen",
            font=("Arial", 11, "bold"),
            width=15
        ).pack(side=tk.RIGHT, padx=10)

        tk.Button(
            btn_frame,
            text="❌ ΑΚΥΡΩΣΗ",
            command=self.window.destroy,
            bg="lightcoral",
            font=("Arial", 11, "bold"),
            width=15
        ).pack(side=tk.RIGHT)

    def save(self):
        # VIEW: παίρνει τιμές από τα widgets
        date = self.date_entry.get()
        time = self.time_entry.get()
        patient = self.patient_entry.get()
        reason = self.reason_text.get("1.0", tk.END).strip()

        # CONTROLLER-ΟΜΟΙΑ ΛΟΓΙΚΗ:
        # εδώ γίνεται validation και callback προς τη λογική αποθήκευσης,
        # άρα αυτό δεν είναι "καθαρό" View
        if all([date, time, patient]):
            if self.callback(date, time, patient, reason):
                messagebox.showinfo("✅ Επιτυχία", "Το ραντεβού αποθηκεύτηκε!")
                self.window.destroy()
            else:
                messagebox.showerror("❌ Σφάλμα", "Δεν μπόρεσε να αποθηκευτεί")
        else:
            messagebox.showwarning("⚠️ Σφάλμα", "Συμπλήρωσε όλα τα πεδία!")


# ==============================
# VIEW + CONTROLLER
# ==============================
# Η ClinicGUI είναι ΜΙΚΤΗ κλάση:
# - VIEW: δημιουργεί το κύριο παράθυρο, Treeview, buttons
# - CONTROLLER: διαχειρίζεται clicks, επιλογές, callbacks και ροή εφαρμογής
#
# Άρα εδώ ΔΕΝ έχουμε καθαρό MVC, αλλά View και Controller μαζί.

class ClinicGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🏥 Διαχείριση Ραντεβού Ιατρείου")
        self.root.geometry("1000x700")
        self.root.minsize(800, 500)

        # MODEL: δημιουργία αντικειμένου βάσης
        self.db = ClinicDB()

        # Δεδομένα που φορτώνονται από το model
        self.appointments = []

        # VIEW: δημιουργία GUI
        self.create_widgets()

        # CONTROLLER: αρχική ανανέωση λίστας
        self.refresh_list()

    def create_widgets(self):
        # VIEW: τίτλος
        title_label = tk.Label(
            self.root,
            text="🏥 ΔΙΑΧΕΙΡΙΣΗ ΡΑΝΤΕΒΟΥ ΙΑΤΡΕΙΟΥ", 
            font=("Arial", 18, "bold"),
            bg="lightblue"
        )
        title_label.pack(pady=10)

        # VIEW: frame πίνακα
        list_frame = tk.Frame(self.root)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # VIEW: scrollbar
        tree_scroll = tk.Scrollbar(list_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # VIEW: στήλες treeview
        columns = ("ID", "Ημερο.", "Ώρα", "Ασθενής", "Λόγος")
        self.tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings", 
            yscrollcommand=tree_scroll.set,
            height=18
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.tree.yview)

        # VIEW: κουμπιά κύριου παραθύρου
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=20, pady=10)

        # CONTROLLER: εδώ τα buttons συνδέονται με μεθόδους χειρισμού ενεργειών
        tk.Button(
            btn_frame,
            text="➕ ΝΕΟ ΡΑΝΤΕΒΟΥ",
            command=self.add_dialog,
            bg="lightgreen",
            font=("Arial", 11, "bold")
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            btn_frame,
            text="✏️ ΕΠΕΞΕΡΓΑΣΙΑ",
            command=self.edit_dialog,
            bg="lightyellow",
            font=("Arial", 11, "bold")
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            btn_frame,
            text="🗑️ ΔΙΑΓΡΑΦΗ",
            command=self.delete_appointment,
            bg="lightcoral",
            font=("Arial", 11, "bold")
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            btn_frame,
            text="🔄 ΑΝΑΝΕΩΣΗ",
            command=self.refresh_list,
            bg="lightgray",
            font=("Arial", 11, "bold")
        ).pack(side=tk.RIGHT, padx=10)

    def refresh_list(self):
        # CONTROLLER: ζητά από το Model τα δεδομένα
        self.appointments = self.db.get_appointments()

        # VIEW: καθαρίζει τον πίνακα
        for item in self.tree.get_children():
            self.tree.delete(item)

        # VIEW + CONTROLLER:
        # παίρνει δεδομένα από το model και τα εμφανίζει στο treeview
        for appt in self.appointments:
            reason_short = (appt['reason'][:25] + "...") if len(appt['reason']) > 25 else appt['reason']
            self.tree.insert("", tk.END, values=(
                appt['id'],
                appt['date'],
                appt['time'],
                appt['patient_name'],
                reason_short
            ))

    def add_dialog(self):
        # CONTROLLER:
        # ανοίγει dialog και καλεί το Model.add_appointment μέσω callback
        dialog = AppointmentDialog(self.root, "➕ Νέο Ραντεβού", self.db.add_appointment)
        self.root.wait_window(dialog.window)
        self.refresh_list()

    def edit_dialog(self):
        # CONTROLLER: έλεγχος επιλογής γραμμής
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Προσοχή", "Επίλεξε ένα ραντεβού πρώτα!")
            return

        # CONTROLLER: εύρεση ID του επιλεγμένου ραντεβού
        values = self.tree.item(selected[0])['values']
        appt_id = values[0]

        # CONTROLLER: αναζήτηση του αντικειμένου στη λίστα
        appt = next((a for a in self.appointments if a['id'] == appt_id), None)

        if appt:
            # CONTROLLER:
            # ανοίγει dialog επεξεργασίας και καλεί update στο Model
            dialog = AppointmentDialog(
                self.root,
                "✏️ Επεξεργασία", 
                lambda d, t, p, r: self.db.update_appointment(appt_id, d, t, p, r),
                appt
            )
            self.root.wait_window(dialog.window)
            self.refresh_list()

    def delete_appointment(self):
        # CONTROLLER: έλεγχος αν έχει επιλεγεί γραμμή
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Προσοχή", "Επίλεξε ραντεβού για διαγραφή!")
            return

        # CONTROLLER: επιβεβαίωση διαγραφής
        if messagebox.askyesno("Επιβεβαίωση", "Θες να ΔΙΑΓΡΑΨΕΙΣ το ραντεβού;"):
            values = self.tree.item(selected[0])['values']
            appt_id = values[0]

            # CONTROLLER: καλεί το Model για διαγραφή
            if self.db.delete_appointment(appt_id):
                messagebox.showinfo("✅", "Διαγράφηκε!")
                self.refresh_list()
            else:
                messagebox.showerror("❌", "Σφάλμα διαγραφής!")


# ==============================
# APPLICATION ENTRY POINT
# ==============================
# Εκκίνηση εφαρμογής.
# Σε καθαρό MVC συνήθως εδώ γίνεται η δημιουργία Model, View, Controller.

if __name__ == "__main__":
    root = tk.Tk()
    app = ClinicGUI(root)
    root.mainloop()
