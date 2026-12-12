package ex01;

import java.util.List;
import java.util.Optional;
import java.util.function.Predicate;

public final class CollectionUtils {
    private CollectionUtils() {
    }

    public static <T> void copier(List<? extends T> source, List<? super T> destination) {
        throw new UnsupportedOperationException("TODO");
    }

    public static <T extends Comparable<? super T>> Optional<T> maximum(
            List<? extends T> elements) {
        throw new UnsupportedOperationException("TODO");
    }

    public static <T> List<T> filtrer(List<? extends T> source, Predicate<? super T> predicat) {
        throw new UnsupportedOperationException("TODO");
    }
}
