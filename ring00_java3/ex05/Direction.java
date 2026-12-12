package ex05;

public enum Direction {
    NORD(-1, 0),
    SUD(1, 0),
    EST(0, 1),
    OUEST(0, -1);

    private final int dLigne;
    private final int dColonne;

    Direction(int dLigne, int dColonne) {
        this.dLigne = dLigne;
        this.dColonne = dColonne;
    }

    public int dLigne() {
        throw new UnsupportedOperationException("TODO");
    }

    public int dColonne() {
        throw new UnsupportedOperationException("TODO");
    }
}
