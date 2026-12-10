import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

def capitalize_names(name):
    # Split the name by spaces and hyphens
    words = name.split()
    capitalized_words = []
    for word in words:
        # Capitalize the first letter of each word
        capitalized_word = word.capitalize()
        # Handle hyphens by capitalizing the letter after the hyphen
        if '-' in capitalized_word:
            parts = capitalized_word.split('-')
            capitalized_parts = [part.capitalize() for part in parts]
            capitalized_word = '-'.join(capitalized_parts)
        capitalized_words.append(capitalized_word)
    return ' '.join(capitalized_words)

# Load data
data = pd.read_csv('agnc_35M.csv')

# Sort data by rank
data = data.sort_values(by='Score', ascending=False)
data["Score"] = data["Score"].round(2)

data["Name"]=data["Name"].apply(capitalize_names)

MR_font_path = "/Library/Fonts/MagicRetro.ttf"  # Path to Arial font on Mac
# arial_font_path = "/System/Library/Fonts/Supplemental/Andale Mono.ttf"
arial_font_path = "/System/Library/Fonts/Supplemental/Georgia.ttf"

# Generate graphics for each race
for race_name, race_data in data.groupby('race_name'):
    # Create a new image for page 1
    fillBackground = (255,255,255)
    fillHeaders = (0,43,91)
    fillName = (212,16,69)

    page1 = Image.new('RGB', (1080, 1080), color=fillBackground)
    draw1 = ImageDraw.Draw(page1)

    page2 = Image.new('RGB', (1080, 1080), color=fillBackground)
    draw2 = ImageDraw.Draw(page2)

    # Draw race graphic
    race_graphic = Image.open(f'triathlon.png')
    race_graphic_resized = race_graphic.resize((360, 360))  # Resize graphic to fit page
    page1.paste(race_graphic_resized, (30, 30))

    # Draw race name
    # race_font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf', size=55)
    race_font = ImageFont.truetype('/Library/Fonts/Lobster-Regular.ttf', size=65)
    draw1.text((550, 90), "Age Group", fill=fillHeaders, font=race_font)
    draw1.text((390, 160), "National Championships", fill=fillHeaders, font=race_font)
    draw1.text((465, 260), "Olympic 35-39 Male", fill=fillName, font=race_font)

    # Draw headers for top five racers
    header_font = ImageFont.truetype(MR_font_path, size=50)

    draw1.text((140, 400), "Rank", fill=fillHeaders, font=header_font)
    draw1.text((500, 400), "Name", fill=fillHeaders, font=header_font)
    draw1.text((902, 400), "Score", fill=fillHeaders, font=header_font)
    header_font2 = ImageFont.truetype(MR_font_path, size=40)
    draw2.text((10, 10), "Rank", fill=fillHeaders, font=header_font2)
    draw2.text((210, 10), "Name", fill=fillHeaders, font=header_font2)
    draw2.text((405, 10), "Score", fill=fillHeaders, font=header_font2)
    draw2.text((560, 10), "Rank", fill=fillHeaders, font=header_font2)
    draw2.text((760, 10), "Name", fill=fillHeaders, font=header_font2)
    draw2.text((955, 10), "Score", fill=fillHeaders, font=header_font2)
    # Draw top five racers
    rank_font = ImageFont.truetype(MR_font_path, size=50)
    name_font = ImageFont.truetype(arial_font_path, size=40)
    score_font = ImageFont.truetype(arial_font_path, size=40)
    y = 490
    rank_font2 = ImageFont.truetype(MR_font_path, size=40)
    name_font2 = ImageFont.truetype(arial_font_path, size=30)
    score_font2 = ImageFont.truetype(arial_font_path, size=29)
    y2=60
    y3 = 60
    rank = 0
    rankAppend = 0
    prevScore = 0
    for i, (_, racer) in enumerate(race_data.head(25).iterrows(), start=1):
        # racer["Name"]=racer["Name"].apply(capitalize_names)
        name_parts = racer["Name"].split(", ")
        racer["Name"] = f"{name_parts[1]} {name_parts[0]}"
        if i<6:
            if racer['Score']==prevScore:
                rankAppend += 1
            else:
                rank+=1
                rank+=rankAppend
                rankAppend = 0
                prevScore = racer['Score']
            # Draw rank
            draw1.text((200, y+5), f"{rank}.", fill=fillHeaders, font=rank_font)
            # Draw name in a semitransparent box
            name_box = Image.new('RGBA', (550, 100), color=(41,31,29, 0))
            name_draw = ImageDraw.Draw(name_box)
            name_width = name_draw.textlength(racer['Name'], font=name_font)
            a = 40
            while name_width > 550:
                a-=5
                name_font = ImageFont.truetype(arial_font_path, size=a)
                name_width = name_draw.textlength(racer['Name'], font=name_font)
            name_x = (550 - name_width) // 2
            name_draw.text((name_x, 20), racer['Name'], fill=fillName, font=name_font)
            page1.paste(name_box, (300, y), mask=name_box.split()[3])

            # Draw score in a semitransparent box
            score_box = Image.new('RGBA', (180, 100), color=(41,31,29, 0))
            score_draw = ImageDraw.Draw(score_box)
            score_width = score_draw.textlength(str(racer['Score']),font=score_font)
            score_x = (180-score_width) // 2
            score_draw.text((score_x,20), str(racer['Score']), fill =fillName, font=score_font)
            page1.paste(score_box, (880, y), mask=score_box.split()[3])
        
            y += 110
        elif i<16:
            if racer['Score']==prevScore:
                rankAppend += 1
            else:
                rank+=1
                rank+=rankAppend
                rankAppend = 0
                prevScore = racer['Score']
            draw2.text((50, y2+10), f"{i}.", fill=fillHeaders, font=rank_font2)

            name_box = Image.new('RGBA', (280, 100), color=(41,31,29, 0))
            name_draw = ImageDraw.Draw(name_box)
            name_font2 = ImageFont.truetype(arial_font_path, size=30)
            a = 30
            name_width = name_draw.textlength(racer['Name'], font=name_font2)
            while name_width > 280:
                a-=5
                name_font2 = ImageFont.truetype(arial_font_path, size=a)
                name_width = name_draw.textlength(racer['Name'], font=name_font2)
            name_x = (280 - name_width) // 2
            name_draw.text((name_x, 20), racer['Name'], fill=fillName, font=name_font2)
            page2.paste(name_box, (120, y2), mask=name_box.split()[3])

            score_box = Image.new('RGBA', (100, 100), color=(41,31,29, 0))
            score_draw = ImageDraw.Draw(score_box)
            score_width = score_draw.textlength(str(racer['Score']),font=score_font2)
            score_x = (100-score_width) // 2
            score_draw.text((score_x,20), str(racer['Score']), fill =fillName, font=score_font2)
            page2.paste(score_box, (410, y2), mask=score_box.split()[3])

            y2 += 100
        else:
            if racer['Score']==prevScore:
                rankAppend += 1
            else:
                rank+=1
                rank+=rankAppend
                rankAppend = 0
                prevScore = racer['Score']
            draw2.text((600, y3+10), f"{i}.", fill=fillHeaders, font=rank_font2)

            name_box = Image.new('RGBA', (280, 100), color=(41,31,29, 0))
            name_draw = ImageDraw.Draw(name_box)
            name_font2 = ImageFont.truetype(arial_font_path, size=30)
            a = 30
            name_width = name_draw.textlength(racer['Name'], font=name_font2)
            while name_width > 280:
                a-=5
                name_font2 = ImageFont.truetype(arial_font_path, size=a)
                name_width = name_draw.textlength(racer['Name'], font=name_font2)
            name_x = (280 - name_width) // 2
            name_draw.text((name_x, 20), racer['Name'], fill=fillName, font=name_font2)
            page2.paste(name_box, (670, y3), mask=name_box.split()[3])

            score_box = Image.new('RGBA', (100, 100), color=(41,31,29, 0))
            score_draw = ImageDraw.Draw(score_box)
            score_width = score_draw.textlength(str(racer['Score']),font=score_font2)
            score_x = (100-score_width) // 2
            score_draw.text((score_x,20), str(racer['Score']), fill =fillName, font=score_font2)
            page2.paste(score_box, (960, y3), mask=score_box.split()[3])

            y3 += 100



    # Save page 1
    page1.save(f'{race_name}_rankings_page1.png')
    page2.save(f'{race_name}_rankings_page2.png')