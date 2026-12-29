import {status} from "./api.ts";
export function admin(body: Record<string,string>) {
    return status(body).receipt ?? "pending";
}
