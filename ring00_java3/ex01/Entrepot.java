package ex01;

import java.util.List;
import java.util.Map;
import java.util.Optional;

public class Entrepot<T extends Comparable<T>> {
    public Entrepot() {
        throw new UnsupportedOperationException("TODO");
    }

    public void ajouterBoite(Boite<T> boite) {
        throw new UnsupportedOperationException("TODO");
    }

    public List<Boite<T>> getBoites() {
        throw new UnsupportedOperationException("TODO");
    }

    public double poidsTotal() {
        throw new UnsupportedOperationException("TODO");
    }

    public Map<T, List<Boite<T>>> regrouperParContenu() {
        throw new UnsupportedOperationException("TODO");
    }

    public Optional<Boite<T>> boitePlusLourde() {
        throw new UnsupportedOperationException("TODO");
    }

    public void trierParPoids(List<Boite<T>> liste) {
        throw new UnsupportedOperationException("TODO");
    }
}
