program prog_1;
const
  var_43: array[1..5] of byte = (32,136,138,140,142);
  var_37: integer = 0;
  var_38: integer = 0;
  var_39: integer = 0;
  var_40: integer = 0;
  var_41: char = ' ';
  var_42: boolean = false;
var
  var_1: array[0..127] of byte;
  var_2: array[0..127] of byte;
  var_3: array[0..127] of byte;
  var_4: array[0..127] of byte;
  var_5: array[1..128] of byte;
  var_6: array[1..128] of byte;
  var_7: array[0..7] of byte;
  var_8: integer;
  var_9: integer;
  var_10: integer;
  var_11: integer;
  var_12: integer;
  var_13: byte;
  var_14: byte;
  var_15: byte;
  fill_2: array[1..1] of byte;
  var_16: byte;
  var_17: byte;
  var_18: byte;
  var_19: byte;
{$A+}
function func_1(par_2: integer): char;
begin
  inline(
      $CD/$AF/$04          (* CALL HEXW *)
  );
  func_1 := 'h';
end;
{$A+}
procedure proc_1(par_3: integer);
begin
  inline(
      $2A/var_9            (* LD HL,(var_9) *)
     /$3A/var_14           (* LD A,(var_14) *)
     /$4F                  (* LD C,A *)
     /$44                  (* LD B,H *)
     /$ED/$69              (* OUT (C),L *)
     /$06/$7F              (* LD B,7FH *)
     /$0D                  (* DEC C *)
     /$2A/par_3            (* LD HL,(par_3) *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
     /$ED/$A2              (* INI *)
  );
end;
{$A+}
procedure proc_2(par_4: integer);
begin
  inline(
      $2A/var_9            (* LD HL,(var_9) *)
     /$3A/var_14           (* LD A,(var_14) *)
     /$4F                  (* LD C,A *)
     /$44                  (* LD B,H *)
     /$ED/$69              (* OUT (C),L *)
     /$06/$80              (* LD B,80H *)
     /$0D                  (* DEC C *)
     /$2A/par_4            (* LD HL,(par_4) *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
     /$ED/$A3              (* OUTI *)
  );
end;
{$A+}
procedure proc_3(par_5: byte; par_6: integer);
var
  var_20: integer;
  var_21: integer;
  var_22: integer;
  var_23: byte;
begin
  var_21 := 4 * (par_5 div 2) + 3;
  var_22 := 1;
  case par_5 of
    0..7:
      begin
        for var_23 := 0 to 7 do
        begin
          if par_5 in [1,3,5,7] then
          begin
            var_20 := 73 - 4 * var_23;
          end
          else
          begin
            var_20 := 4 * var_23 + 6;
          end;
          if par_6 and var_22 = 0 then
          begin
            gotoxy(var_20,var_21);
            write('[~]');
            gotoxy(var_20,var_21 + 1);
            write('|',var_23:1,'|');
            gotoxy(var_20,var_21 + 2);
            write('[_]');
          end
          else
          begin
            gotoxy(var_20,var_21);
            write('XXX');
            gotoxy(var_20,var_21 + 1);
            write('XXX');
            gotoxy(var_20,var_21 + 2);
            write('XXX');
          end;
          var_22 := 2 * var_22;
        end;
        if par_5 in [0,2,4,6] then
        begin
          gotoxy(5,var_21 + 1);
        end
        else
        begin
          gotoxy(76,var_21 + 1);
        end;
        write(par_5 + 1:1);
        if par_5 in [1,3,5,7] then
        begin
          gotoxy(5,var_21 + 5);
        end
        else
        begin
          gotoxy(76,var_21 + 1);
        end;
      end;
    8:
      begin
        for var_23 := 0 to 13 do
        begin
          var_20 := 4 * var_23 + var_23 div 2 + (var_23 + 1) div 8 + 6;
          if var_23 > 12 then
          begin
            var_20 := var_20 + 6;
          end;
          if par_6 and var_22 = 0 then
          begin
            gotoxy(var_20,var_21);
            write('[~]');
            gotoxy(var_20,var_21 + 1);
            write('| |');
            gotoxy(var_20,var_21 + 2);
            write('[_]');
          end
          else
          begin
            gotoxy(var_20,var_21);
            write('XXX');
            gotoxy(var_20,var_21 + 1);
            write('XXX');
            gotoxy(var_20,var_21 + 2);
            write('XXX');
          end;
          var_22 := 2 * var_22;
        end;
      end;
    9:
      begin
        for var_23 := 0 to 1 do
        begin
          var_20 := 12 * var_23 + 52;
          gotoxy(var_20,23);
          if par_6 and var_22 = 0 then
          begin
            write('[|||||]');
          end
          else
          begin
            write('XXXXXXX');
          end;
          var_22 := 2 * var_22;
        end;
      end;
  end;
end;
{$A+}
procedure proc_4(par_7: byte);
var
  var_24: integer;
  var_25: integer;
  var_26: byte;
begin
  var_25 := 4 * (par_7 div 2) + 3;
  case par_7 of
    0..7:
      begin
        for var_26 := 0 to 7 do
        begin
          if par_7 in [1,3,5,7] then
          begin
            var_24 := 73 - 4 * var_26;
          end
          else
          begin
            var_24 := 4 * var_26 + 6;
          end;
          gotoxy(var_24,var_25);
          write(':::');
          gotoxy(var_24,var_25 + 1);
          write(': :');
          gotoxy(var_24,var_25 + 2);
          write(':::');
        end;
      end;
  end;
end;
{$A+}
procedure proc_5;
var
  var_27: byte;
begin
  clrscr;
  write(' ------------------------------------------------------------------------------');
  for var_27 := 2 to 23 do
  begin
    gotoxy(1,var_27);
    write('|');
    gotoxy(80,var_27);
    write('|');
  end;
  write(' ___!!!!!!!!!!!!!!!!!!!!!!!!!!!_____^^^^^^^^___________________________________');
  for var_27 := 0 to 7 do
  begin
    if var_27 > var_8 then
    begin
      proc_4(var_27);
    end
    else
    begin
      proc_3(var_27,0);
    end;
  end;
  proc_3(8,0);
  proc_3(9,0);
  gotoxy(39,4);
  write('(C)');
  gotoxy(39,5);
  write('JWG');
  gotoxy(38,6);
  write('03/86');
  lowvideo;
  gotoxy(37,2);
  write('RAF',512:5);
  gotoxy(54,2);
  write(512 div 8:2,' K - chips');
  gotoxy(38,8);
  write('D-Lauf');
  gotoxy(38,10);
  write('Fehler');
  gotoxy(38,13);
  write('A-Lauf');
  gotoxy(38,15);
  write('Fehler');
  gotoxy(19,22);
  write(func_1(var_14));
  gotoxy(16,22);
  write(func_1(var_13));
  gotoxy(19,23);
  write('I/O');
  normvideo;
  gotoxy(16,22);
  write('  ');
  gotoxy(20,22);
  write(',');
end;
{$A+}
procedure proc_6;
begin
  if keypressed then
  begin
    read(kbd,var_41);
    var_42 := true;
    gotoxy(1,1);
    write('#');
  end;
end;
{$A+}
procedure proc_7;
begin
  if var_41 in ['x','X','q','Q',#3] then
  begin
    gotoxy(1,24);
    halt;
  end;
  if var_42 then
  begin
    gotoxy(1,1);
    repeat
    until keypressed;
    read(kbd,var_41);
    if var_41 in ['x','X','q','Q',#3] then
    begin
      gotoxy(1,24);
      halt;
    end;
    var_42 := false;
    write(' ');
  end;
end;
{$A+}
function func_2: byte;
var
  var_28: byte;
  var_29: byte;
  var_30: integer;
begin
  gotoxy(36,23);
  lowvideo;
  write('Data Check');
  normvideo;
  var_39 := var_39 + 1;
  gotoxy(39,9);
  write(var_39:4);
  gotoxy(5,4);
  for var_28 := 0 to var_8 do
  begin
    var_16 := 0;
    var_30 := var_28 * 512;
    for var_9 := var_30 to var_30 + 512 - 1 do
    begin
      inline(
          $2A/var_9            (* LD HL,(var_9) *)
         /$3A/var_14           (* LD A,(var_14) *)
         /$4F                  (* LD C,A *)
         /$44                  (* LD B,H *)
         /$ED/$69              (* OUT (C),L *)
         /$06/$7F              (* LD B,7FH *)
         /$0D                  (* DEC C *)
         /$AF                  (* XOR A *)
         /$5F                  (* LD E,A *)
         /$ED/$78              (* IN A,(C) *)
         /$67                  (* LD H,A *)
         /$2F                  (* CPL *)
         /$ED/$79              (* OUT (C),A *)
         /$ED/$50              (* IN D,(C) *)
         /$AA                  (* XOR D *)
         /$B3                  (* OR E *)
         /$5F                  (* LD E,A *)
         /$ED/$61              (* OUT (C),H *)
         /$10/$F1              (* DJNZ 2D27H *)
         /$ED/$78              (* IN A,(C) *)
         /$67                  (* LD H,A *)
         /$2F                  (* CPL *)
         /$ED/$79              (* OUT (C),A *)
         /$ED/$50              (* IN D,(C) *)
         /$AA                  (* XOR D *)
         /$B3                  (* OR E *)
         /$5F                  (* LD E,A *)
         /$ED/$61              (* OUT (C),H *)
         /$3A/var_16           (* LD A,(var_16) *)
         /$B3                  (* OR E *)
         /$32/var_16           (* LD (var_16),A *)
      );
    end;
    var_7[var_28] := var_16;
    var_15 := var_15 or var_16;
    proc_6;
    proc_7;
    proc_3(var_28,var_16);
  end;
  var_17 := 255;
  for var_29 := 0 to var_8 do
  begin
    var_17 := var_17 and var_7[var_29];
  end;
  if var_17 and 15 <> 0 then
  begin
    var_11 := var_11 or 2;
  end;
  if var_17 and 240 <> 0 then
  begin
    var_11 := var_11 or 4;
  end;
  proc_3(8,var_11);
  func_2 := var_15;
  if var_15 <> 0 then
  begin
    var_37 := var_37 + 1;
  end;
  gotoxy(39,11);
  write(var_37:4);
end;
{$A+}
procedure proc_8;
var
  var_31: byte;
  var_32: byte;
  var_33: byte;
  var_34: byte;
  var_35: integer;
  var_36: integer;
begin
  var_40 := var_40 + 1;
  gotoxy(39,14);
  write(var_40:4);
  var_18 := 0;
  var_12 := 0;
  var_11 := 0;
  for var_31 := 0 to 127 do
  begin
    var_2[var_31] := random(128);
    var_4[var_31] := var_31;
  end;
  var_9 := 0;
  proc_1(addr(var_5));
  proc_2(addr(var_4));
  proc_1(addr(var_3));
  var_34 := 1;
  var_33 := var_3[0] + 1;
  for var_31 := 1 to 127 do
  begin
    var_32 := var_3[var_31];
    if var_32 = var_33 then
    begin
      var_34 := var_34 + 1;
    end
    else
    begin
      var_18 := var_18 or var_34;
      var_34 := 1;
    end;
    var_33 := var_32 + 1;
  end;
  var_34 := var_34 and 127;
  var_18 := var_18 or var_34;
  var_15 := var_18;
  proc_2(addr(var_5));
  proc_6;
  gotoxy(19,18);
  var_35 := 1;
  for var_31 := 0 to 6 do
  begin
    if var_18 and var_35 <> 0 then
    begin
      write(var_31:3);
    end
    else
    begin
      write('   ');
    end;
    var_35 := 2 * var_35;
  end;
  var_36 := 0;
  var_35 := 1;
  while var_36 <= var_10 do
  begin
    var_9 := var_36;
    proc_1(addr(var_6));
    proc_2(addr(var_4));
    proc_1(addr(var_3));
    while var_35 <= var_10 do
    begin
      var_9 := var_35;
      proc_1(addr(var_5));
      proc_2(addr(var_2));
      var_9 := var_36;
      proc_1(addr(var_1));
      proc_2(addr(var_4));
      var_9 := var_35;
      proc_2(addr(var_5));
      for var_31 := 0 to 127 do
      begin
        if var_3[var_31] <> var_1[var_31] then
        begin
          var_12 := var_12 or var_35;
        end;
      end;
      var_35 := 2 * var_35;
    end;
    var_9 := var_36;
    proc_2(addr(var_6));
    if var_36 = 0 then
    begin
      var_36 := 1;
    end
    else
    begin
      var_36 := 2 * var_36;
    end;
    var_35 := 2 * var_36;
  end;
  if var_12 <> 0 then
  begin
    var_15 := 255;
  end;
  proc_6;
  gotoxy(40,18);
  var_35 := 1;
  for var_31 := 7 to 18 do
  begin
    if var_12 and var_35 <> 0 then
    begin
      write(var_31:3);
    end
    else
    begin
      write('   ');
    end;
    var_35 := 2 * var_35;
  end;
  if var_18 and 3 <> 0 then
  begin
    var_11 := var_11 or 16;
  end;
  if var_18 and 12 <> 0 then
  begin
    var_11 := var_11 or 32;
  end;
  if var_18 and 48 <> 0 then
  begin
    var_11 := var_11 or 256;
  end;
  if var_18 and 64 <> 0 then
  begin
    var_11 := var_11 or 512;
  end;
  if 512 = 512 then
  begin
    var_35 := var_12 div 2;
  end
  else
  begin
    var_35 := var_12;
  end;
  if (var_35 xor var_18) and var_35 and 127 <> 0 then
  begin
    var_11 := var_11 or 1;
  end;
  if 512 = 512 then
  begin
    var_35 := var_12 and 257;
    if var_35 = 257 then
    begin
      var_11 := var_11 or 512;
    end;
    if var_35 = 1 then
    begin
      var_11 := var_11 or 1;
    end;
    if var_35 = 256 then
    begin
      var_11 := var_11 or 64;
    end;
    if var_12 and 3584 <> 0 then
    begin
      var_11 := var_11 or 64 or 128;
    end;
  end;
  if 512 = 128 then
  begin
    if var_12 and 128 <> 0 then
    begin
      var_11 := var_11 or 1 or 128;
    end;
    if var_12 and 768 <> 0 then
    begin
      var_11 := var_11 or 64 or 128;
    end;
  end;
  proc_3(8,var_11);
  if var_15 <> 0 then
  begin
    var_38 := var_38 + 1;
  end;
  gotoxy(39,16);
  write(var_38:4);
  proc_7;
end;
begin
  writeln;
  writeln;
  writeln;
  write('                   RAF');
  write(512:4);
  writeln(' - Test : zerstoerungsfrei !');
  writeln('                   -----------------------------------');
  var_8 := 8;
  repeat
    var_8 := 8;
    writeln;
    write('Wieviel Baenke sind zu testen ? (1 .. 8), [<cr> = 8]  ');
    readln(var_8);
  until (var_8 > 0) and (var_8 < 9);
  repeat
    writeln;
    writeln('Daten-Port Adressen:');
    write('<cr>: ',func_1(var_43[1]),'     ');
    for var_19 := 2 to 5 do
    begin
      write(var_19 - 1:1,': ',func_1(var_43[var_19]),'     ');
    end;
    writeln;
    writeln;
    write('select: ');
    var_19 := 0;
    readln(var_19);
  until (var_19 >= 0) and (var_19 < 5);
  var_13 := var_43[var_19 + 1];
  var_14 := var_13 + 1;
  var_10 := var_8 * 512 - 1;
  var_8 := var_8 - 1;
  proc_5;
  lowvideo;
  gotoxy(4,18);
  write('Adr-Fehlerbits:');
  normvideo;
  gotoxy(18,2);
  write('zerstoerungsfreier');
  gotoxy(46,2);
  write('Test');
  repeat
    var_11 := 0;
    var_15 := 0;
    if func_2 = 0 then
    begin
      gotoxy(36,23);
      write(' Test ADR ');
      for var_19 := 1 to 1 do
      begin
        proc_8;
      end;
    end;
  until var_39 >= 9999;
end.
