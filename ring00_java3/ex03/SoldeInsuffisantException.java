package ex03;

public class SoldeInsuffisantException extends RuntimeException {
    private static final long serialVersionUID = 1L;
    private final double soldeActuel;
    private final double montantDemande;

    public SoldeInsuffisantException(double soldeActuel, double montantDemande) {
        super("Solde insuffisant");
        this.soldeActuel = soldeActuel;
        this.montantDemande = montantDemande;
        throw new UnsupportedOperationException("TODO");
    }

    public double getSoldeActuel() {
        throw new UnsupportedOperationException("TODO");
    }

    public double getMontantDemande() {
        throw new UnsupportedOperationException("TODO");
    }
}
