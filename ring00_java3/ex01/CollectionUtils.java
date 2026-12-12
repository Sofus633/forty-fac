package ex01;

import java.util.Comparator;
import java.util.List;
import java.util.Optional;

public final class CollectionUtils {
    private CollectionUtils() {
    }

    public static <T> Optional<T> premier(List<T> liste) {
        throw new UnsupportedOperationException("TODO");
    }

    public static <T extends Comparable<T>> Optional<T> maximum(List<T> elements) {
        throw new UnsupportedOperationException("TODO");
    }

    public static <T extends Comparable<T>> Optional<T> minimum(List<T> elements) {
        throw new UnsupportedOperationException("TODO");
    }

    public static double sommeNombres(List<? extends Number> valeurs) {
        throw new UnsupportedOperationException("TODO");
    }

    public static <T> Comparator<Boite<T>> parPoidsDecroissant() {
        throw new UnsupportedOperationException("TODO");
    }
}
