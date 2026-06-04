<?php

namespace App\Models;

use App\Models\Proyek;
use App\Models\DetailRab;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class Rab extends Model
{
    use HasFactory;

    protected $table = 'rab';

    protected $fillable = [
        'proyek_id',
        'total_biaya',
        'estimasi_waktu',
        'keterangan',
    ];

    public function proyek()
    {
        return $this->belongsTo(Proyek::class, 'proyek_id');
    }

    public function detailRab()
    {
        return $this->hasMany(DetailRab::class, 'rab_id');
    }
}
