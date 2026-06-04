<?php

namespace App\Models;

use App\Models\Rab;
use App\Models\Satuan;
use App\Models\Material;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class DetailRab extends Model
{
    use HasFactory;

    protected $table = 'detail_rab';

    protected $fillable = [
        'rab_id',
        'material_id',
        'satuan_id',
        'volume',
        'harga_satuan',
        'subtotal',
    ];

    public function rab()
    {
        return $this->belongsTo(Rab::class, 'rab_id');
    }

    public function material()
    {
        return $this->belongsTo(Material::class, 'material_id');
    }

    public function satuan()
    {
        return $this->belongsTo(Satuan::class, 'satuan_id');
    }
}
