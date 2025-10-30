<h1 align="center">
  <br>
  Tugas Besar 1 IF3070 Dasar Inteligensi Artifisial 
  <br>
  Pencarian Solusi Pengepakan Barang (Bin Packing Problem) dengan Local Search
  <br>
</h1>

## Penjelasan Tugas
  *Bin Packing Problem* merupakan salah satu permasalahan klasik dalam bidang optimasi kombinatorial dan kecerdasan buatan. Permasalahan ini berfokus pada bagaimana cara menempatkan sekumpulan barang dengan ukuran berbeda ke dalam sejumlah kontainer (bin) yang memiliki kapasitas sama, dengan tujuan utama menggunakan jumlah kontainer sesedikit mungkin tanpa melampaui kapasitas yang tersedia. Dalam konteks tugas besar ini, setiap barang memiliki atribut ID dan ukuran (misalnya dalam satuan kilogram atau volume meter kubik), sedangkan setiap kontainer memiliki kapasitas maksimum yang sama. Setiap barang harus dimasukkan ke salah satu kontainer, dan solusi yang valid harus memastikan tidak ada kontainer yang melampaui kapasitas maksimum. <br />
  Pendekatan yang digunakan adalah pendekatan *local search* dengan tiga algoritma utama: *Hill-Climbing (HC)* yang memperbaiki solusi dengan berpindah ke neighbor state lebih baik hingga mencapai *local optimum*; *Simulated Annealing (SA)* yang menggunakan pendekatan probabilistik untuk sesekali menerima solusi lebih buruk agar dapat keluar dari *local optimum*; dan *Genetic Algorithm (GA)* yang meniru proses evolusi melalui crossover dan mutation untuk menghasilkan solusi generasi baru yang lebih baik. Setiap algoritma bekerja dengan operasi utama berupa pemindahan atau pertukaran barang antar kontainer, meminimalkan jumlah kontainer tanpa melebihi kapasitas maksimum.

## Objective Function
Dalam penyelesaian Bin Packing Problem, tujuan utama yang ingin dicapai adalah meminimalkan jumlah kontainer yang digunakan tanpa melebihi kapasitas yang telah ditentukan. Selain itu, solusi yang baik juga harus memanfaatkan ruang pada setiap kontainer secara efisien. Berdasarkan pertimbangan tersebut, fungsi objektif dirancang untuk menilai kualitas suatu state berdasarkan tiga komponen utama, yaitu penalti kelebihan kapasitas (*overload penalty*), penalti jumlah kontainer (*container count penalty*), dan penalti tingkat kekosongan (*vacancy penalty*). Dengan itu, didapat rumus *objective function* sebagai berikut.
<div align="center">
<img src="doc/gambar/objective.jpg" alt="Objective Function" width="500">
</div>

## Cara Menjalanan Kode Secara Lokal 
1. Lakukan *clone repository*
```sh
  git clone https://github.com/adyarofa/IF3070_Tubes1_Cimolite
```
2. Buka folder hasil *clone*
```sh
  cd IF3070_Tubes1_Cimolite
```
3. Buka folder dan src folder
```sh
  cd src
```
4. Ubah *dictionary* dari barang yang akan dimasukkan ke kontainer dengan mengubah file kontainer.json
  
5. Jalankan program *main* dari kode
```sh
  python main.py
```

## Pembagian Tugas
| Nama (NIM) | Tugas |
| ------------- | ------------- |
| Florecita Natawirya (18223040)  | Simulated Annealing dan Laporan |
| Allodya Qonnita Arofa (18223054)  | Genetic Algorithm dan Laporan  |
| Wijaksara Aptaluhung (18223088)  | Hill Climbing (4 tipe) dan Integrasi Algoritma  |

## Reference 
Boyer, C. (2024). MULTIMAGIE.COM - Schroeppel’s proof. Multimagie.com. http://www.multimagie.com/English/Schroeppel63.htm <br />
Diyar Waysi, et al. “Optimization by Nature: A Review of Genetic Algorithm Techniques.” Indonesian Journal of Computer Science, vol. 14, no. 1, 7 Feb. 2025, https://doi.org/10.33022/ijcs.v14i1.4596. <br />
Eglese, R.W. “Simulated Annealing: A Tool for Operational Research.” European Journal of Operational Research, vol. 46, no. 3, June 1990, pp. 271–281, https://doi.org/10.1016/0377-2217(90)90001-r. <br />
GeeksforGeeks. “Difference between Hill Climbing and Simulated Annealing Algorithm.” www.geeksforgeeks.org/machine-learning/difference-between-hill-climbing-and-simulated-annealing-algorithm/. <br />
“Genetic Algorithms.” GeeksforGeeks, 29 June 2017, www.geeksforgeeks.org/dsa/genetic-algorithms/.<br />
“Hill Climbing in Artificial Intelligence.” GeeksforGeeks, 12 Dec. 2017, www.geeksforgeeks.org/artificial-intelligence/introduction-hill-climbing-artificial-intelligence/.<br />
McKee, Amberle. “Genetic Algorithm: Complete Guide with Python Implementation.” Datacamp.com, DataCamp, www.datacamp.com/tutorial/genetic-algorithm-python.<br />
Russel, Stuart, and Peter Norvig. Artificial Intelligence: A Modern Approach. 4th ed., Prentice Hall, 2021.<br />
Tahsin Soyak. “Hill Climbing Algorithm: A Comprehensive Guide - Tahsin Soyak - Medium.” medium.com/@tahsinsoyakk/hill-climbing-algorithm-a-comprehensive-guide-46e33f1ecc02. <br />
Slide Kuliah IF3070 - Foundations of Artificial Intelligence.



## Author
Florecita Natawirya / 18223040 <br>
Allodya Qonnita Arofa / 18223054 <br>
Wijaksara Aptaluhung / 18223088
