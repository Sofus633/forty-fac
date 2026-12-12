package ex05;

public sealed interface Action
        permits Action.Deplacer, Action.Recharger, Action.Livrer {

    record Deplacer(Direction direction) implements Action {
    }

    record Recharger(int quantite) implements Action {
    }

    record Livrer(String colisId) implements Action {
    }
}
