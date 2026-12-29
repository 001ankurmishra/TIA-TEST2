import {status} from "./api.ts";
export function web(body: Record<string,string>) {
    return status(body).receipt.toUpperCase();
}
