package ex02;

public sealed interface Expression
        permits Expression.Const, Expression.Add, Expression.Mul, Expression.Div {

    record Const(double valeur) implements Expression {
    }

    record Add(Expression gauche, Expression droite) implements Expression {
        public Add {
            throw new UnsupportedOperationException("TODO");
        }
    }

    record Mul(Expression gauche, Expression droite) implements Expression {
        public Mul {
            throw new UnsupportedOperationException("TODO");
        }
    }

    record Div(Expression gauche, Expression droite) implements Expression {
        public Div {
            throw new UnsupportedOperationException("TODO");
        }
    }
}
