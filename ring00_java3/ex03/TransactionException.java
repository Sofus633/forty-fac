package ex03;

public class TransactionException extends Exception {
    private static final long serialVersionUID = 1L;

    public TransactionException(String message) {
        super(message);
        throw new UnsupportedOperationException("TODO");
    }

    public TransactionException(String message, Throwable cause) {
        super(message, cause);
        throw new UnsupportedOperationException("TODO");
    }
}
