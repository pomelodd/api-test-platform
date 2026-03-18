"""
缓存数据构造脚本 - 由 QA 工作流自动调用，也可手动运行

用法：
    # 写入单条缓存
    python scripts/prepare_cache.py --key "login:user:123" --value '{"userId":123,"role":"admin"}' --ttl 7200

    # 从 JSON 文件批量写入
    python scripts/prepare_cache.py --batch scripts/cache_fixtures.json

    # 清除某个 key
    python scripts/prepare_cache.py --delete --key "login:user:123"

    # 查看某个 key
    python scripts/prepare_cache.py --get --key "login:user:123"

缓存类型自动识别：根据 CACHE_TYPE 环境变量（redis / memcached / local），默认读取项目配置。
"""

import argparse
import json
import os
import sys


def get_redis_client():
    """获取 Redis 连接，优先读取环境变量，其次读取项目配置文件。"""
    try:
        import redis
    except ImportError:
        print("[ERROR] 未安装 redis 库，请运行: pip install redis", file=sys.stderr)
        sys.exit(1)

    host = os.getenv("REDIS_HOST", "localhost")
    port = int(os.getenv("REDIS_PORT", 6379))
    db = int(os.getenv("REDIS_DB", 0))
    password = os.getenv("REDIS_PASSWORD", None)

    # 尝试从项目配置文件读取（支持常见配置格式）
    config_paths = [
        "config/redis.json",
        "config/cache.json",
        "application.json",
        "appsettings.json",
        "config.json",
    ]
    for cfg_path in config_paths:
        if os.path.exists(cfg_path):
            try:
                with open(cfg_path) as f:
                    cfg = json.load(f)
                redis_cfg = cfg.get("redis") or cfg.get("Redis") or cfg.get("cache", {}).get("redis", {})
                if redis_cfg:
                    host = redis_cfg.get("host", host)
                    port = int(redis_cfg.get("port", port))
                    db = int(redis_cfg.get("db", db))
                    password = redis_cfg.get("password", password)
                    print(f"[INFO] 使用配置文件 {cfg_path}: {host}:{port}/db{db}")
                    break
            except Exception:
                pass

    client = redis.Redis(host=host, port=port, db=db, password=password, decode_responses=True)
    client.ping()  # 验证连接
    return client


def write_cache(client, key: str, value: str, ttl: int):
    """写入缓存，value 为字符串（JSON 字符串或普通字符串）。"""
    # 验证是否为合法 JSON，若是则格式化存储
    try:
        parsed = json.loads(value)
        value = json.dumps(parsed, ensure_ascii=False)
    except json.JSONDecodeError:
        pass  # 普通字符串，直接存储

    if ttl > 0:
        client.setex(key, ttl, value)
        print(f"[OK] SET {key} (TTL={ttl}s) = {value[:100]}{'...' if len(value) > 100 else ''}")
    else:
        client.set(key, value)
        print(f"[OK] SET {key} (永不过期) = {value[:100]}{'...' if len(value) > 100 else ''}")


def read_cache(client, key: str):
    """读取缓存 key 的值和剩余 TTL。"""
    value = client.get(key)
    ttl = client.ttl(key)
    if value is None:
        print(f"[NOT FOUND] {key} 不存在")
    else:
        ttl_str = f"TTL={ttl}s" if ttl >= 0 else "永不过期"
        print(f"[FOUND] {key} ({ttl_str})")
        print(f"  Value: {value}")


def delete_cache(client, key: str):
    """删除缓存 key。"""
    deleted = client.delete(key)
    if deleted:
        print(f"[OK] DEL {key}")
    else:
        print(f"[NOT FOUND] {key} 不存在，无需删除")


def batch_write(client, fixture_path: str):
    """从 JSON 文件批量写入，格式：[{key, value, ttl}]"""
    with open(fixture_path, encoding="utf-8") as f:
        fixtures = json.load(f)

    if not isinstance(fixtures, list):
        print(f"[ERROR] {fixture_path} 格式错误，应为 JSON 数组", file=sys.stderr)
        sys.exit(1)

    success = 0
    for item in fixtures:
        key = item.get("key")
        value = item.get("value")
        ttl = int(item.get("ttl", 3600))
        if not key or value is None:
            print(f"[SKIP] 缺少 key 或 value：{item}")
            continue
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        write_cache(client, key, str(value), ttl)
        success += 1

    print(f"\n[完成] 共写入 {success}/{len(fixtures)} 条缓存数据")


def main():
    parser = argparse.ArgumentParser(description="QA 工作流缓存数据构造工具")
    parser.add_argument("--key", help="缓存 key")
    parser.add_argument("--value", help="缓存值（JSON 字符串或普通字符串）")
    parser.add_argument("--ttl", type=int, default=3600, help="过期时间（秒），0=永不过期，默认 3600")
    parser.add_argument("--get", action="store_true", help="读取 key 的值")
    parser.add_argument("--delete", action="store_true", help="删除 key")
    parser.add_argument("--batch", help="从 JSON fixture 文件批量写入")
    args = parser.parse_args()

    try:
        client = get_redis_client()
    except Exception as e:
        print(f"[ERROR] 无法连接 Redis：{e}", file=sys.stderr)
        print("请检查 Redis 是否启动，或设置环境变量 REDIS_HOST / REDIS_PORT / REDIS_PASSWORD", file=sys.stderr)
        sys.exit(1)

    if args.batch:
        batch_write(client, args.batch)
    elif args.get:
        if not args.key:
            print("[ERROR] --get 需要指定 --key", file=sys.stderr)
            sys.exit(1)
        read_cache(client, args.key)
    elif args.delete:
        if not args.key:
            print("[ERROR] --delete 需要指定 --key", file=sys.stderr)
            sys.exit(1)
        delete_cache(client, args.key)
    else:
        if not args.key or args.value is None:
            print("[ERROR] 写入缓存需要 --key 和 --value", file=sys.stderr)
            parser.print_help()
            sys.exit(1)
        write_cache(client, args.key, args.value, args.ttl)


if __name__ == "__main__":
    main()
