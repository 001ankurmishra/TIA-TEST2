class Billing {
    static String total(String price) {
        return Money.round(price);
    }
}
