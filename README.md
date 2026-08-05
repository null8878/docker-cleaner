# docker-cleaner

A zero-dependency Python CLI that wraps the `docker` CLI to reclaim disk space.

## Features

- `prune-images` — remove dangling images (`docker images -f dangling=true`)
- `prune-containers` — remove exited containers
- `prune-volumes` — remove unused volumes
- `prune-cache` — remove the builder build cache
- `prune-all` — run every prune above
- `--dry-run` — report what would be removed without deleting anything

## Usage

```bash
python3 docker_cleaner.py --dry-run prune-all
python3 docker_cleaner.py prune-images
python3 docker_cleaner.py prune-containers
python3 docker_cleaner.py prune-volumes
python3 docker_cleaner.py prune-all
```

## Example

```bash
$ python3 docker_cleaner.py --dry-run prune-all
== Pruning dangling images ==
0 dangling image(s) found.
[dry-run] docker image prune -f
== Pruning exited containers ==
2 exited container(s) would be removed.
[dry-run] docker container prune -f
== Pruning unused volumes ==
[dry-run] docker volume prune -f
== Pruning build cache ==
[dry-run] docker builder prune -f
```

## Requirements

- Python 3.7+
- The `docker` CLI available on `PATH` (it is invoked via `subprocess`)

## License

MIT — see [LICENSE](LICENSE).
