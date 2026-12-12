package ex05;

public record Position(int ligne, int colonne) {
    public Position deplacer(Direction dir) {
        throw new UnsupportedOperationException("TODO");
    }
}
