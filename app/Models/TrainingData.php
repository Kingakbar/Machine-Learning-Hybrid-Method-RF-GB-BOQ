<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class TrainingData extends Model
{
    use HasFactory;

    protected $table = 'training_data';

    protected $fillable = [
        'jenis_proyek',
        'luas_area',
        'volume_pekerjaan',
        'jumlah_tenaga_kerja',
        'durasi_hari',
        'biaya_total',
    ];
}
