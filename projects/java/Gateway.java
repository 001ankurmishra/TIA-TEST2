class Gateway {
    public static void main(String[] args) {
        System.out.println(Customers.eligible(args[0]));
        System.out.println(Billing.total("1.245"));
    }
}
