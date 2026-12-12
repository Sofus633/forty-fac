package ex05;

public sealed interface Action
        permits Action.Deplacer, Action.Recharger, Action.Livrer {

    <R> R accept(ActionVisitor<R> visitor);

    record Deplacer(Direction direction) implements Action {
        @Override
        public <R> R accept(ActionVisitor<R> visitor) {
            throw new UnsupportedOperationException("TODO");
        }
    }

    record Recharger(int quantite) implements Action {
        @Override
        public <R> R accept(ActionVisitor<R> visitor) {
            throw new UnsupportedOperationException("TODO");
        }
    }

    record Livrer(String colisId) implements Action {
        @Override
        public <R> R accept(ActionVisitor<R> visitor) {
            throw new UnsupportedOperationException("TODO");
        }
    }
}
