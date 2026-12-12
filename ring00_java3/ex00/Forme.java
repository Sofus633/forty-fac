package ex00;

public abstract class Forme implements Redimensionnable {
    protected Point centre;

    protected Forme(Point centre) {
        throw new UnsupportedOperationException("TODO");
    }

    public Point getCentre() {
        throw new UnsupportedOperationException("TODO");
    }

    public void deplacer(double dx, double dy) {
        throw new UnsupportedOperationException("TODO");
    }

    public abstract double aire();

    public abstract double perimetre();
}
