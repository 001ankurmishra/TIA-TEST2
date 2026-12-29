import java.math.*;

class Money {
    static String round(String price) {
        return new BigDecimal(price).setScale(2, RoundingMode.HALF_EVEN).toString();
    }
}
