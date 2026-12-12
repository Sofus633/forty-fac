package ex03;

public class CompteBancaire {
    public CompteBancaire(String titulaire, double soldeInitial) {
        throw new UnsupportedOperationException("TODO");
    }

    public String getTitulaire() {
        throw new UnsupportedOperationException("TODO");
    }

    public double getSolde() {
        throw new UnsupportedOperationException("TODO");
    }

    public void deposer(double montant) {
        throw new UnsupportedOperationException("TODO");
    }

    public void retirer(double montant) {
        throw new UnsupportedOperationException("TODO");
    }

    public void transfererVers(CompteBancaire destination, double montant)
            throws TransactionException {
        throw new UnsupportedOperationException("TODO");
    }

    public static void transfererAvecJournal(
            CompteBancaire source,
            CompteBancaire destination,
            double montant,
            JournalSession journal) throws TransactionException {
        throw new UnsupportedOperationException("TODO");
    }
}
