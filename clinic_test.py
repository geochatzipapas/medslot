"""
TESTS ΓΙΑ ΤΗΝ ΚΛΑΣΗ ClinicDB - UNIT TESTS ΜΕ MOCKING
Έλεγχος των μεθόδων του Model χωρίς πραγματική σύνδεση στη βάση δεδομένων
"""

import unittest
from unittest.mock import MagicMock, patch  # Mocking εργαλεία για απομόνωση εξωτερικών dependencies

from app import ClinicDB  # Εισαγωγή της κλάσης που δοκιμάζουμε από το app.py
"""
Το mock στα unit tests είναι ένα "ψεύτικο αντικείμενο" που χρησιμοποιούμε για να δοκιμάσουμε τον κώδικά μας 
χωρίς πραγματικές εξωτερικές εξαρτήσεις (όπως database, API, αρχεία, GUI).
Το @patch αντικαθιστα προσωρινα τη συναρτηση συνδεσης στην βαση με ενα ψευτικο αντικειμενο
ωστε να μην καλει την πραγματικη mysql βαση στα test
"""

class TestClinicDB(unittest.TestCase):
    """
    TestCase για την κλάση ClinicDB (Model layer)
    Κάθε μέθοδος ξεκινά με test_ και ελέγχει μία συγκεκριμένη λειτουργία
    """

    @patch('app.mysql.connector.connect')
    def test_get_appointments(self, mock_connect):
        """
        TEST 1: Έλεγχος ανάκτησης ραντεβού από τη βάση
        - Mockάρει τη σύνδεση MySQL
        - Ελέγχει ότι επιστρέφονται σωστά δεδομένα
        - Επαληθεύει ότι τρέχει το σωστό SQL query
        """
        # ΔΗΜΙΟΥΡΓΙΑ MOCK ΑΝΤΙΚΕΙΜΕΝΩΝ
        mock_conn = MagicMock()      # Mock connection object
        mock_cursor = MagicMock()    # Mock cursor object
        
        # ΡΥΘΜΙΣΗ MOCK ΑΠΑΝΤΗΣΕΩΝ
        mock_connect.return_value = mock_conn           # connect() επιστρέφει mock connection
        mock_conn.cursor.return_value = mock_cursor     # cursor() επιστρέφει mock cursor
        mock_cursor.fetchall.return_value = [           # fetchall() επιστρέφει ψεύτικα δεδομένα
            {'id': 1, 'date': '2026-04-01', 'time': '09:00:00', 
             'patient_name': 'Maria', 'reason': 'Checkup'}
        ]

        # ΕΚΤΕΛΕΣΗ TEST
        db = ClinicDB()                    # Δημιουργία ClinicDB instance
        result = db.get_appointments()     # Κλήση μεθόδου

        # ΕΛΕΓΧΟΙ ΑΠΟΤΕΛΕΣΜΑΤΟΣ
        self.assertEqual(len(result), 1)                    # 1 ραντεβού επιστράφηκε
        self.assertEqual(result[0]['patient_name'], 'Maria') # Σωστό όνομα ασθενούς
        
        # ΕΛΕΓΧΟΣ SQL QUERY
        mock_cursor.execute.assert_called_once_with(
            "SELECT * FROM appointments ORDER BY date, time"
        )

    @patch('app.mysql.connector.connect')
    def test_add_appointment(self, mock_connect):
        """
        TEST 2: Έλεγχος εισαγωγής νέου ραντεβού (INSERT)
        - Ελέγχει ότι η μέθοδος επιστρέφει True
        - Επαληθεύει INSERT query και commit()
        """
        # ΡΥΘΜΙΣΗ MOCK
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        # ΕΚΤΕΛΕΣΗ
        db = ClinicDB()
        result = db.add_appointment('2026-04-01', '09:00', 'Maria', 'Checkup')

        # ΕΛΕΓΧΟΙ
        self.assertTrue(result)  # Η εισαγωγή πέτυχε
        mock_cursor.execute.assert_called_once()  # SQL INSERT εκτελέστηκε
        mock_conn.commit.assert_called_once()     # Commit έγινε

    @patch('app.mysql.connector.connect')
    def test_update_appointment(self, mock_connect):
        """
        TEST 3: Έλεγχος ενημέρωσης ραντεβού (UPDATE)
        - Δοκιμάζει ενημέρωση υπάρχοντος ραντεβού (ID=1)
        - Ελέγχει SQL UPDATE και commit
        """
        # ΡΥΘΜΙΣΗ MOCK
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        # ΕΚΤΕΛΕΣΗ
        db = ClinicDB()
        result = db.update_appointment(1, '2026-04-02', '10:00', 'Giannis', 'Review')

        # ΕΛΕΓΧΟΙ
        self.assertTrue(result)  # Ενημέρωση πέτυχε
        mock_cursor.execute.assert_called_once()  # UPDATE query εκτελέστηκε
        mock_conn.commit.assert_called_once()     # Αλλαγές αποθηκεύτηκαν

    @patch('app.mysql.connector.connect')
    def test_delete_appointment(self, mock_connect):
        """
        TEST 4: Έλεγχος διαγραφής ραντεβού (DELETE)
        - Δοκιμάζει διαγραφή ραντεβού με ID=5
        - Ελέγχει DELETE query με σωστό ID parameter
        """
        # ΡΥΘΜΙΣΗ MOCK
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        # ΕΚΤΕΛΕΣΗ
        db = ClinicDB()
        result = db.delete_appointment(5)

        # ΕΛΕΓΧΟΙ
        self.assertTrue(result)  # Διαγραφή πέτυχε
        mock_cursor.execute.assert_called_once_with(
            "DELETE FROM appointments WHERE id=%s", (5,)
        )  # Σωστό SQL με parameter ID=5
        mock_conn.commit.assert_called_once()

    @patch('app.messagebox.showerror')
    @patch('app.mysql.connector.connect', side_effect=Exception("DB Error"))
    def test_connect_failure_returns_none(self, mock_connect, mock_showerror):
        """
        TEST 5: Έλεγχος αποτυχίας σύνδεσης με τη βάση
        - Προσομοιώνει σφάλμα σύνδεσης (Exception)
        - Ελέγχει ότι η connect() επιστρέφει None
        - Επαληθεύει εμφάνιση error message
        """
        # ΡΥΘΜΙΣΗ MOCK - side_effect=Exception προκαλεί σφάλμα σύνδεσης
        db = ClinicDB()
        result = db.connect()

        # ΕΛΕΓΧΟΙ
        self.assertIsNone(result)  # Σε σφάλμα σύνδεσης επιστρέφει None
        mock_showerror.assert_called_once_with(
            "Σφάλμα ΒΔ", "Έλεγξε σύνδεση MySQL"
        )  # Σωστό μήνυμα σφάλματος


if __name__ == '__main__':
    """
    ΚΑΘΕΞΟΔΗ ΕΚΤΕΛΕΣΗΣ TESTS
    • Τρέχει όλα τα tests αυτόματα
    • Εμφανίζει αναλυτικά αποτελέσματα (OK/FAIL)
    • Χρήση: python clinic_test.py
    """
    unittest.main()
