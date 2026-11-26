-- ============================================
-- ΔΗΜΙΟΥΡΓΙΑ ΒΑΣΗΣ ΔΕΔΟΜΕΝΩΝ ΙΑΤΡΕΙΟΥ
-- ============================================

CREATE DATABASE IF NOT EXISTS clinic_db;
USE clinic_db;

-- ============================================
-- ΔΗΜΙΟΥΡΓΙΑ ΠΙΝΑΚΑ APPOINTMENTS
-- ============================================

CREATE TABLE IF NOT EXISTS appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL,
    time TIME NOT NULL,
    patient_name VARCHAR(100) NOT NULL,
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- ΑΡΧΙΚΑ ΔΕΔΟΜΕΝΑ
-- ============================================

INSERT INTO appointments (date, time, patient_name, reason) VALUES
('2026-04-01', '09:00:00', 'Μαρία Παπαδοπούλου', 'Γενικός έλεγχος'),
('2026-04-01', '10:30:00', 'Γιώργος Νικολάου', 'Πόνος στο στομάχι'),
('2026-04-02', '12:00:00', 'Ελένη Κωνσταντίνου', 'Επανεξέταση'),
('2026-04-03', '14:15:00', 'Νίκος Δημητρίου', 'Έλεγχος πίεσης');
