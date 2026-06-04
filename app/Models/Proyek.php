<?php

namespace App\Models;

use App\Models\Rab;
use App\Models\LogAi;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class Proyek extends Model
{
    use HasFactory;

    protected $table = 'proyek';

    protected $fillable = [
        'nama_proyek',
        'lokasi',
        'jenis_proyek',
        'luas_area',
        'volume_pekerjaan',
        'jumlah_tenaga_kerja',
        'estimasi_biaya_awal',
        'tanggal_mulai',
        'tanggal_selesai',
        'status',
    ];

    public function rab()
    {
        return $this->hasOne(Rab::class, 'proyek_id');
    }

    public function logAi()
    {
        return $this->hasMany(LogAi::class, 'proyek_id');
    }
}
