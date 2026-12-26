# Appendix B extension · PLC standby and telemetry recovery

Run from the repository root with Python 3.8 or later. This standalone experiment produces `standby.csv`, `backlog.csv` and `summary.json` in the chosen directory. The five core experiments retain their own entry point.

```sh
python extension/deployment.py --out results/deployment
python extension/deployment.py --age-ms 1 --drain-bytes-s 10240 --out results/deployment_boundary
python extension/deployment.py --help
```

**Standby exercise.** Before running the script, predict the interval between applied outputs from the last command's age at failure (3 ms) and the serial delays for detection, ownership transfer, validation and delivery (8, 4, 5 and 2 ms). Read both clock columns in the event CSV. The next output arrives 19 ms after failure, or 22 ms after the preceding output. The 20 ms inter-update limit therefore fails. In the boundary experiment, changing the age to 1 ms gives a gap of exactly 20 ms and satisfies the inclusive limit. If stages overlap on a particular installation, measure the overlapping intervals before using a serial sum.

**Telemetry exercise.** Sixteen channels at ten records per second, each occupying 64 bytes, produce 10,240 bytes/s. A 900 s outage builds 9,216,000 bytes, requiring 11,520,000 bytes with a 25% capacity reserve. After reconnection a 30,720 bytes/s service must also handle ongoing generation. The backlog therefore clears 450 s after reconnection, at elapsed time 1,350 s. The second command sets service equal to generation: the pre-existing backlog stays constant. Predict how quickly it would grow if the service were reduced further.

The buffer model integrates constant rates, allows the queue to grow without loss, and reports payload bytes before filesystem or protocol overhead. The CSV grid is only a way to display the exact calculation. It also includes the reconnect instant, observation end and clearance instant if they fall in the displayed interval. The summary gives analytical clearance time after reconnection, or `null` if a standing or growing backlog prevents sustained clearance.

**Français.** Depuis la racine du dépôt, exécuter la première commande. Comparer les 19 ms après la panne aux 22 ms entre sorties appliquées. Vérifier que la file se vide en 450 s, puis expliquer pourquoi elle reste constante lors du deuxième essai.

**Nederlands.** Voer de eerste opdracht uit vanuit de hoofdmap. Vergelijk 19 ms vanaf de storing met 22 ms tussen twee toegepaste uitgangen. Controleer de leeglooptijd van 450 s en verklaar waarom de achterstand bij de tweede proef gelijk blijft.

**Tiếng Việt.** Chạy lệnh đầu ở thư mục gốc. So sánh 19 ms kể từ khi xảy ra lỗi với 22 ms giữa hai lần áp dụng đầu ra. Kiểm tra thời gian giải phóng lượng dữ liệu tồn là 450 s rồi giải thích vì sao lượng tồn giữ nguyên trong phép thử thứ hai.
