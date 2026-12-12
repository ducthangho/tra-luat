"""Bổ sung mọi đường kiểm kê; được giàn rework2 nạp trước khi đo. Chỉ sửa bản sao."""
for label, old in [('A8-rieng-goi','set(goi) == '),('A8-rieng-mong','set(mong) == '),
                   ('A9-rieng-goi','len(goi) == '),('A9-rieng-mong','len(mong) == '),
                   ('A10-rieng-dac-ta','len(dac_ta) == '),('A10-rieng-mien','len(mien) == ')]:
    add(label, edit('kiem_bo_sinh',old,''), rc=0)
add('A10-F1.4-go-cap-dem-phan-biet',edit('kiem_bo_sinh','len(mien) == ','',s=edit('kiem_bo_sinh','len(dac_ta) == ','')))
add('A19-F1.5-go-ten-chr',edit('_hang_doi_so_doc_lap',' and n.func.id == "chr"',''))
add('A13-khong-sua-va-go-neo',edit('kiem_bo_sinh',' == dac_ta','',s=edit(a137,'if (d[0], tuple(sorted(set(d[1]))) if len(d) > 1 else ()) == bo:','if False:')))
# A12/A13: chạy đúng cùng kích thích với chốt đã gỡ, không coi xanh là suite tự bắt.
for label, new in [('vang','cu + "khong-co-neo"'),('lap','""')]:
    s=edit(a137,'bang(s.count(cu) == 1, "Q: neo phải duy nhất")','cu = '+new)
    add('A12-go-chot-neo-'+label,s,rc=4 if label=='lap' else 3)
s=edit(a137,'if (d[0], tuple(sorted(set(d[1]))) if len(d) > 1 else ()) == bo:','if False:')
s=edit(a137,'bang(da_sua > 0, f"Q: không lời gọi nào của bộ {bo!r} được sửa")','pass',s=s)
add('A13-go-chot-dem-khong-sua',s)
add('A13-go-chot-dem-va-neo-khong-sua',edit('kiem_bo_sinh',' == dac_ta','',s=s))
# Mỗi thành phần của assertion kết quả được bỏ riêng, cùng một kích thích sai.
condition='(rc, dong) == (0, "") if xanh else rc == 3 and dong.startswith(f"DO:{dich}:miền đối số lệch đặc tả:")'
for label, cond, val, replacement in [
    ('duong-rc','xanh','(3, "")','dong == "" if xanh else rc == 3 and dong.startswith(f"DO:{dich}:miền đối số lệch đặc tả:")'),
    ('duong-output','xanh','(0, "thua")','rc == 0 if xanh else rc == 3 and dong.startswith(f"DO:{dich}:miền đối số lệch đặc tả:")'),
    ('am-rc','not xanh','(4, "DO:"+dich+":miền đối số lệch đặc tả:")','(rc, dong) == (0, "") if xanh else dong.startswith(f"DO:{dich}:miền đối số lệch đặc tả:")'),
    ('am-dau','not xanh','(3, "DO:ca_khac:loi_khac")','(rc, dong) == (0, "") if xanh else rc == 3')]:
    s=edit(a137,'rc, dong = ns["chay_ca"](dich)','rc, dong = '+val+' if '+cond+' else ns["chay_ca"](dich)')
    add('A15-co-chot-'+label,s)
    add('A15-go-chot-'+label,edit(a137,condition,replacement,s=s),rc=0)
for v in ['True','False']:
    s=edit(a138,'ra = m.kiem_v4({"gate_output": "passed " + C_TEN}, thu)','ra = ["sai"] if v4 == '+v+' else m.kiem_v4({"gate_output": "passed " + C_TEN}, thu)')
    add('A16-go-chot-nhan-'+v,edit(a138,'ra == ([] if v4 else [f"$.gate_output: bo_sinh_cu_sau_cutover:{C_TEN}"])','True',s=s),ca=a138,rc=0)
add('A17-go-handler-KeyError',edit(a138,'except KeyError as e:', 'except LookupErrorImpossible as e:',s=src.replace('class TinHieuChotCa(AssertionError):','LookupErrorImpossible = type("LookupErrorImpossible", (Exception,), {})\n\n\nclass TinHieuChotCa(AssertionError):')),ca=a138,rc=4,module=manifest['g:kiem_v4:385:42']['src'])
for phu in ['C_PHU','"~them~"','"prefix" + C_PHU','C_PHU + "suffix"']:
    for part,val,remain in [('trang-thai','("sai", [] if phu == C_PHU else ["v4_phu_thuoc_la"])','kq[1] == ly'),('ly-do','("passed" if phu == C_PHU else "not_measured", ["sai"])','kq[0] == tt')]:
        s=edit(a138,'ky(G().kiem_tep(tep, thu),','ky('+val+' if phu == '+phu+' else G().kiem_tep(tep, thu),')
        add('A18-go-chot-'+phu+'-'+part,edit('ky','kq == (tt, ly)',remain,s=s),ca=a138,rc=0)
# Gỡ từng điều kiện hình dạng. 0 nghĩa dư thừa trong miền nguồn còn lại; 3 là ca bắt.
for label,old,new,rc in [
    ('Constant','isinstance(n, ast.Constant)','False',3),
    ('Tuple','isinstance(n, ast.Tuple)','False',3),
    ('BinOp','isinstance(n, ast.BinOp) and ','',3),
    ('Add',' and isinstance(n.op, ast.Add)','',0),
    ('Call','isinstance(n, ast.Call) and ','',0),
    ('Name',' and isinstance(n.func, ast.Name)','',0),
    ('mot-doi-so','len(n.args) == 1 and ','',0),
    ('keywords','not n.keywords and ','',0),
    ('Constant-doi-so',' and isinstance(n.args[0], ast.Constant)','',0),
    ('int','\n                and type(n.args[0].value) is int','',0)]:
    add('A20-go-'+label,edit('_hang_doi_so_doc_lap',old,new),rc=rc)
s=edit('kiem_bo_sinh','for cam, bo_loai, so, vang in BO_SINH_MONG:','for cam, bo_loai, so, vang in BO_SINH_MONG[:3]:')
add('A21-cat-vong',s,ca=a136)
s=edit('kiem_bo_sinh','len(goi) == ','',s=s)
add('A21-cat-vong-va-go-ve-goi',edit('kiem_bo_sinh','set(goi) == ','',s=s),ca=a136)
# Phần lỗi vô can bổ sung: không đổi lỗi thành chốt.
add('B3-duyet-AttributeError',edit('_hang_doi_so_doc_lap','ast.walk(cay)','(_ for _ in ()).throw(AttributeError("duyet loi"))'),ca=a135,rc=4)
for ex in ['KeyError','IndexError']:
    add('B4-literal-'+ex,edit('_hang_doi_so_doc_lap','return n.value',f'raise {ex}("literal vo can")'),ca=a135,rc=4)
for ex in ['ValueError','TypeError']:
    s=edit('_hang_doi_so_doc_lap','return n.value',f'raise {ex}("literal khong hop le")')
    add('B4-go-handler-'+ex,edit('_hang_doi_so_doc_lap','except (ValueError, TypeError):','except OSError:',s=s),ca=a135,rc=4)
add('B5-exec',edit(a137,'exec(compile(s, __file__, "exec"), ns)','raise OSError("exec loi")'),rc=4)
add('B5-doc-gia',edit(a137,'return s if p == Path(__file__) else doc_that(p, *a, **k)','raise OSError("doc gia loi")'),rc=3)  # ca con HONG/4, ca kiểm chứng từ chối kết quả ấy
add('B6-fixture-v4',edit(a138,'byte, p = mau_c(v4=v4)','raise KeyError("fixture v4 loi")'),ca=a138,rc=4)
add('B6-ky',edit('ky','bang(kq == (tt, ly), f"{nhan}: mong {(tt, ly)}, được {kq}")','raise KeyError("ky loi")'),ca=a138,rc=4)
