package ex01;

public class Boite<T> implements Comparable<Boite<T>> {
    private final T contenu;
    private final double poids;

    public Boite(T contenu, double poids) {
        this.contenu = contenu;
        this.poids = poids;
        throw new UnsupportedOperationException("TODO");
    }

    public T getContenu() {
        throw new UnsupportedOperationException("TODO");
    }

    public double getPoids() {
        throw new UnsupportedOperationException("TODO");
    }

    @Override
    public int compareTo(Boite<T> autre) {
        throw new UnsupportedOperationException("TODO");
    }

    @Override
    public boolean equals(Object o) {
        throw new UnsupportedOperationException("TODO");
    }

    @Override
    public int hashCode() {
        throw new UnsupportedOperationException("TODO");
    }

    @Override
    public String toString() {
        throw new UnsupportedOperationException("TODO");
    }
}
